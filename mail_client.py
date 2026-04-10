"""
メール取得モジュール
IMAP接続とメール検索、添付ファイル取得処理
"""

import imaplib
import email
from email.header import decode_header
from datetime import datetime, timedelta
from typing import List, Tuple, Optional, Callable
import os

from logger_setup import get_logger
from utils import match_keyword, sanitize_filename, get_filename_with_serial, ensure_folder_exists


class MailClient:
    """IMAP接続とメール処理を管理するクラス"""
    
    def __init__(self):
        """初期化"""
        self.logger = get_logger()
        self.imap = None
        self.connected = False
    
    def connect(
        self,
        server: str,
        port: int,
        username: str,
        password: str,
        security: str
    ) -> Tuple[bool, str]:
        """
        IMAPサーバーに接続
        
        Args:
            server: サーバー名
            port: ポート番号
            username: ユーザー名
            password: パスワード
            security: セキュリティ設定 ("SSL/TLS", "STARTTLS", "なし")
            
        Returns:
            (成功フラグ, メッセージ) のタプル
        """
        try:
            self.logger.info(f"IMAP接続開始: {server}:{port}")
            
            if security == "SSL/TLS":
                self.imap = imaplib.IMAP4_SSL(server, port, timeout=10)
            elif security == "STARTTLS":
                self.imap = imaplib.IMAP4(server, port, timeout=10)
                self.imap.starttls()
            else:  # "なし"
                self.imap = imaplib.IMAP4(server, port, timeout=10)
            
            self.imap.login(username, password)
            self.connected = True
            msg = f"接続成功しました。"
            self.logger.info(msg)
            return True, msg
            
        except imaplib.IMAP4.error as e:
            msg = f"IMAP接続エラー。サーバーの設定を確認してください: {str(e)}"
            self.logger.error(msg)
            return False, msg
        except Exception as e:
            msg = f"接続エラーが発生しました: {str(e)}"
            self.logger.error(msg)
            return False, msg
    
    def disconnect(self) -> None:
        """接続を切断"""
        try:
            if self.imap:
                self.imap.close()
                self.imap.logout()
        except Exception as e:
            self.logger.warning(f"切断エラー: {e}")
        finally:
            self.connected = False
    
    def _decode_subject(self, subject_header: str) -> str:
        """
        MIMEエンコードされた件名をデコード
        
        Args:
            subject_header: エンコードされた件名
            
        Returns:
            デコードされた件名
        """
        try:
            decoded_parts = decode_header(subject_header)
            subject = ""
            for part, charset in decoded_parts:
                if isinstance(part, bytes):
                    charset = charset or "utf-8"
                    subject += part.decode(charset, errors="replace")
                else:
                    subject += str(part)
            return subject
        except Exception:
            return subject_header or ""
    
    def search_and_fetch(
        self,
        date_from: str,
        date_to: str,
        subject_keyword: str,
        attachment_keyword: str,
        save_folder: str,
        progress_callback: Optional[Callable[[str], None]] = None
    ) -> dict:
        """
        メールを検索し、条件に合った添付ファイルを保存
        
        Args:
            date_from: 開始日（YYYY-MM-DD）
            date_to: 終了日（YYYY-MM-DD）
            subject_keyword: 件名キーワード
            attachment_keyword: 添付ファイル名キーワード
            save_folder: 保存先フォルダ
            progress_callback: 進捗コールバック関数
            
        Returns:
            処理結果の辞書
            {
                'total_mails': 総取得メール数,
                'matched_mails': 条件一致メール数,
                'saved_files': 保存したファイル数,
                'errors': エラー数,
                'error_list': エラー詳細リスト
            }
        """
        result = {
            'total_mails': 0,
            'matched_mails': 0,
            'saved_files': 0,
            'errors': 0,
            'error_list': []
        }
        
        if not self.connected:
            msg = "接続されていません"
            self.logger.error(msg)
            result['error_list'].append(msg)
            result['errors'] += 1
            return result
        
        try:
            # INBOXを選択
            self.logger.info("INBOXを選択中...")
            if progress_callback:
                progress_callback("INBOXを選択中...")
            
            status, mailbox_data = self.imap.select("INBOX")
            if status != "OK":
                msg = "INBOXの選択に失敗しました"
                self.logger.error(msg)
                result['error_list'].append(msg)
                result['errors'] += 1
                return result
            
            # 日付範囲で検索
            self.logger.info(f"メール検索: {date_from} から {date_to}")
            if progress_callback:
                progress_callback(f"メール検索中: {date_from} から {date_to}")
            
            # IMAP検索条件を構篆 (DD-Mon-YYYY 形式に変換)
            from_imap = self._convert_date_to_imap_format(date_from)
            to_imap = self._convert_date_to_imap_format(self._get_next_day(date_to))
            
            if not from_imap or not to_imap:
                msg = "日付形式をIMAP形式に変換できません"
                self.logger.error(msg)
                result['error_list'].append(msg)
                result['errors'] += 1
                return result
            
            search_criteria = f'SINCE {from_imap} BEFORE {to_imap}'
            self.logger.info(f"IMAP検索条件: {search_criteria}")
            status, email_ids = self.imap.search(None, search_criteria)
            
            if status != "OK":
                msg = "メール検索に失敗しました"
                self.logger.error(msg)
                result['error_list'].append(msg)
                result['errors'] += 1
                return result
            
            email_id_list = email_ids[0].split()
            result['total_mails'] = len(email_id_list)
            self.logger.info(f"検索対象メール件数: {result['total_mails']}")
            if progress_callback:
                progress_callback(f"対象メール: {result['total_mails']}件")
            
            # 各メールを処理
            for idx, email_id in enumerate(email_id_list):
                try:
                    if progress_callback:
                        progress_callback(f"処理中: {idx + 1}/{result['total_mails']}")
                    
                    status, msg_data = self.imap.fetch(email_id, "(RFC822)")
                    if status != "OK":
                        continue
                    
                    msg_raw = msg_data[0][1]
                    msg = email.message_from_bytes(msg_raw)
                    
                    # 件名を取得
                    subject_raw = msg.get("Subject", "")
                    subject = self._decode_subject(subject_raw)
                    
                    # 件名で一致判定
                    if not match_keyword(subject, subject_keyword):
                        continue
                    
                    result['matched_mails'] += 1
                    self.logger.info(f"条件一致メール: {subject}")
                    
                    # 添付ファイルを処理
                    saved_count = self._process_attachments(
                        msg, subject, attachment_keyword, save_folder
                    )
                    result['saved_files'] += saved_count
                    
                except Exception as e:
                    error_msg = f"メール処理エラー (ID: {email_id}): {str(e)}"
                    self.logger.error(error_msg)
                    result['error_list'].append(error_msg)
                    result['errors'] += 1
                    continue
            
            self.logger.info(f"処理完了 - 検索: {result['total_mails']}, 一致: {result['matched_mails']}, 保存: {result['saved_files']}, エラー: {result['errors']}")
            if progress_callback:
                progress_callback(f"処理完了")
            
        except Exception as e:
            error_msg = f"検索・取得エラー: {str(e)}"
            self.logger.error(error_msg)
            result['error_list'].append(error_msg)
            result['errors'] += 1
        
        return result
    
    def _get_next_day(self, date_str: str) -> str:
        """
        日付文字列から次の日の日付を取得（IMAP検索用）
        
        Args:
            date_str: 日付（YYYY-MM-DD）
            
        Returns:
            次の日（YYYY-MM-DD）
        """
        try:
            dt = datetime.strptime(date_str, "%Y-%m-%d")
            next_day = dt + timedelta(days=1)
            return next_day.strftime("%Y-%m-%d")
        except Exception:
            return date_str
    
    def _convert_date_to_imap_format(self, date_str: str) -> Optional[str]:
        """
        YYYY-MM-DD 形式の日付を IMAP 形式（DD-Mon-YYYY）に変換
        
        Args:
            date_str: 日付（YYYY-MM-DD）
            
        Returns:
            IMAP形式の日付文字列、変換失敗時はNone
        """
        try:
            dt = datetime.strptime(date_str, "%Y-%m-%d")
            # IMAP検索フォーマット: DD-Mon-YYYY (例: 15-Apr-2024)
            return dt.strftime("%d-%b-%Y")
        except Exception:
            return None
    
    def _process_attachments(
        self,
        msg: email.message.Message,
        subject: str,
        attachment_keyword: str,
        save_folder: str
    ) -> int:
        """
        メールの添付ファイルを処理
        
        Args:
            msg: メッセージオブジェクト
            subject: メール件名
            attachment_keyword: ファイル名キーワード
            save_folder: 保存先フォルダ
            
        Returns:
            保存したファイル数
        """
        saved_count = 0
        
        # 保存フォルダを確保
        if not ensure_folder_exists(save_folder):
            self.logger.error(f"フォルダ作成失敗: {save_folder}")
            return 0
        
        # 添付ファイルを走査
        for part in msg.walk():
            if part.get_content_disposition() != "attachment":
                continue
            
            try:
                filename = part.get_filename()
                if not filename:
                    continue
                
                # ファイル名をデコード
                filename = self._decode_filename(filename)
                
                # .xlsx 拡張子かチェック
                if not filename.lower().endswith(".xlsx"):
                    continue
                
                # ファイル名キーワードで絞り込み
                if not match_keyword(filename, attachment_keyword):
                    continue
                
                # ファイル名を安全な形式に修正
                safe_filename = sanitize_filename(filename)
                
                # 連番を付与（同名ファイルが存在する場合）
                final_filename = get_filename_with_serial(save_folder, safe_filename)
                final_path = os.path.join(save_folder, final_filename)
                
                # ファイルを保存
                with open(final_path, "wb") as f:
                    f.write(part.get_payload(decode=True))
                
                saved_count += 1
                self.logger.info(f"保存完了: {final_filename} (件名: {subject})")
                
            except Exception as e:
                self.logger.error(f"添付ファイル処理エラー: {str(e)}")
                continue
        
        return saved_count
    
    def _decode_filename(self, filename: str) -> str:
        """
        MIMEエンコードされたファイル名をデコード
        
        Args:
            filename: エンコードされたファイル名
            
        Returns:
            デコードされたファイル名
        """
        try:
            if filename.startswith("=?"):
                decoded_parts = decode_header(filename)
                decoded = ""
                for part, charset in decoded_parts:
                    if isinstance(part, bytes):
                        charset = charset or "utf-8"
                        decoded += part.decode(charset, errors="replace")
                    else:
                        decoded += str(part)
                return decoded
            return filename
        except Exception:
            return filename

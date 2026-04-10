"""
GUI モジュール
tkinter による GUI インターフェース
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import threading
from typing import Optional, Callable

from config_manager import ConfigManager
from mail_client import MailClient
from logger_setup import get_logger
from utils import (
    validate_date_format,
    validate_date_range,
    ensure_folder_exists
)


class MailAppGUI:
    """メール添付取得ツールのGUI"""
    
    def __init__(self, root: tk.Tk):
        """
        初期化
        
        Args:
            root: tkinter ルートウィンドウ
        """
        self.root = root
        self.root.title("入金管理表 添付取得ツール")
        self.root.geometry("900x750")
        self.root.resizable(True, True)
        
        self.logger = get_logger()
        self.config_manager = ConfigManager()
        self.mail_client = MailClient()
        self.processing = False
        
        # ログレベルを上げてコンソール出力を抑制
        self.logger.setLevel(30)  # WARNING以上のみ
        
        # GUI コンポーネントの作成
        self._create_widgets()
        
        # 設定の読み込み
        self._load_config_to_gui()
    
    def _create_widgets(self) -> None:
        """GUI コンポーネントを作成"""
        
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky="nsew")
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(7, weight=1)
        
        # ===== 1. メール接続設定セクション =====
        self._create_mail_section(main_frame, row=0)
        
        # ===== 2. 取得条件セクション =====
        self._create_filter_section(main_frame, row=1)
        
        # ===== 3. 保存先設定セクション =====
        self._create_save_section(main_frame, row=2)
        
        # ===== 4. ボタンセクション =====
        self._create_button_section(main_frame, row=3)
        
        # ===== 5. ログ表示セクション =====
        self._create_log_section(main_frame, row=4)
        
        # ===== 6. 結果表示セクション =====
        self._create_result_section(main_frame, row=5)
    
    def _create_mail_section(self, parent: ttk.Frame, row: int) -> None:
        """メール接続設定セクションの作成"""
        frame = ttk.LabelFrame(parent, text="メール接続設定", padding="10")
        frame.grid(row=row, column=0, sticky="ew", padx=5, pady=5)
        frame.columnconfigure(1, weight=1)
        
        # サーバー名
        ttk.Label(frame, text="サーバー名:").grid(row=0, column=0, sticky="w", padx=5, pady=3)
        self.server_entry = ttk.Entry(frame, width=40)
        self.server_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=3)
        
        # ポート番号
        ttk.Label(frame, text="ポート番号:").grid(row=1, column=0, sticky="w", padx=5, pady=3)
        self.port_entry = ttk.Entry(frame, width=40)
        self.port_entry.insert(0, "993")
        self.port_entry.grid(row=1, column=1, sticky="ew", padx=5, pady=3)
        
        # ユーザー名
        ttk.Label(frame, text="ユーザー名:").grid(row=2, column=0, sticky="w", padx=5, pady=3)
        self.username_entry = ttk.Entry(frame, width=40)
        self.username_entry.grid(row=2, column=1, sticky="ew", padx=5, pady=3)
        
        # パスワード
        ttk.Label(frame, text="パスワード:").grid(row=3, column=0, sticky="w", padx=5, pady=3)
        self.password_entry = ttk.Entry(frame, width=40, show="*")
        self.password_entry.grid(row=3, column=1, sticky="ew", padx=5, pady=3)
        
        # セキュリティ設定
        ttk.Label(frame, text="セキュリティ:").grid(row=4, column=0, sticky="w", padx=5, pady=3)
        self.security_var = tk.StringVar(value="SSL/TLS")
        security_frame = ttk.Frame(frame)
        security_frame.grid(row=4, column=1, sticky="w", padx=5, pady=3)
        ttk.Radiobutton(security_frame, text="SSL/TLS", variable=self.security_var, value="SSL/TLS").pack(side="left", padx=5)
        ttk.Radiobutton(security_frame, text="STARTTLS", variable=self.security_var, value="STARTTLS").pack(side="left", padx=5)
        ttk.Radiobutton(security_frame, text="なし", variable=self.security_var, value="なし").pack(side="left", padx=5)
    
    def _create_filter_section(self, parent: ttk.Frame, row: int) -> None:
        """取得条件セクションの作成"""
        frame = ttk.LabelFrame(parent, text="取得条件", padding="10")
        frame.grid(row=row, column=0, sticky="ew", padx=5, pady=5)
        frame.columnconfigure(1, weight=1)
        frame.columnconfigure(3, weight=1)
        
        # 開始日
        ttk.Label(frame, text="開始日 (YYYY-MM-DD):").grid(row=0, column=0, sticky="w", padx=5, pady=3)
        self.date_from_entry = ttk.Entry(frame, width=20)
        self.date_from_entry.grid(row=0, column=1, sticky="w", padx=5, pady=3)
        
        # 終了日
        ttk.Label(frame, text="終了日 (YYYY-MM-DD):").grid(row=0, column=2, sticky="w", padx=5, pady=3)
        self.date_to_entry = ttk.Entry(frame, width=20)
        self.date_to_entry.grid(row=0, column=3, sticky="w", padx=5, pady=3)
        
        # 件名キーワード
        ttk.Label(frame, text="件名に含む文字列:").grid(row=1, column=0, sticky="w", padx=5, pady=3)
        self.subject_entry = ttk.Entry(frame, width=40)
        self.subject_entry.grid(row=1, column=1, columnspan=3, sticky="ew", padx=5, pady=3)
        
        # 添付ファイル名キーワード
        ttk.Label(frame, text="附ファイル名に含む (任意):").grid(row=2, column=0, sticky="w", padx=5, pady=3)
        self.attachment_entry = ttk.Entry(frame, width=40)
        self.attachment_entry.grid(row=2, column=1, columnspan=3, sticky="ew", padx=5, pady=3)
    
    def _create_save_section(self, parent: ttk.Frame, row: int) -> None:
        """保存先設定セクションの作成"""
        frame = ttk.LabelFrame(parent, text="保存先設定", padding="10")
        frame.grid(row=row, column=0, sticky="ew", padx=5, pady=5)
        frame.columnconfigure(1, weight=1)
        
        ttk.Label(frame, text="保存先フォルダ:").grid(row=0, column=0, sticky="w", padx=5, pady=3)
        
        folder_frame = ttk.Frame(frame)
        folder_frame.grid(row=0, column=1, sticky="ew", padx=5, pady=3)
        folder_frame.columnconfigure(0, weight=1)
        
        self.folder_entry = ttk.Entry(folder_frame)
        self.folder_entry.grid(row=0, column=0, sticky="ew", padx=3)
        
        ttk.Button(folder_frame, text="参照...", command=self._browse_folder).grid(row=0, column=1, padx=3)
    
    def _create_button_section(self, parent: ttk.Frame, row: int) -> None:
        """ボタンセクションの作成"""
        frame = ttk.Frame(parent)
        frame.grid(row=row, column=0, sticky="ew", padx=5, pady=5)
        frame.columnconfigure(0, weight=1)
        
        button_frame = ttk.Frame(frame)
        button_frame.pack()
        
        ttk.Button(button_frame, text="設定読込", command=self._load_config).pack(side="left", padx=3)
        ttk.Button(button_frame, text="設定保存", command=self._save_config).pack(side="left", padx=3)
        ttk.Button(button_frame, text="接続テスト", command=self._test_connection).pack(side="left", padx=3)
        ttk.Button(button_frame, text="実行開始", command=self._start_execution).pack(side="left", padx=3)
        ttk.Button(button_frame, text="終了", command=self.root.quit).pack(side="left", padx=3)
    
    def _create_log_section(self, parent: ttk.Frame, row: int) -> None:
        """ログ表示セクションの作成"""
        frame = ttk.LabelFrame(parent, text="実行ログ", padding="10")
        frame.grid(row=row, column=0, sticky="nsew", padx=5, pady=5)
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)
        
        self.log_text = scrolledtext.ScrolledText(
            frame,
            width=100,
            height=10,
            wrap=tk.WORD,
            state=tk.DISABLED
        )
        self.log_text.grid(row=0, column=0, sticky="nsew", padx=3, pady=3)
    
    def _create_result_section(self, parent: ttk.Frame, row: int) -> None:
        """結果表示セクションの作成"""
        frame = ttk.LabelFrame(parent, text="処理結果", padding="10")
        frame.grid(row=row, column=0, sticky="ew", padx=5, pady=5)
        
        self.result_text = tk.Text(frame, height=6, width=80, state=tk.DISABLED)
        self.result_text.pack(fill="both", expand=True)
    
    def _log_to_gui(self, message: str) -> None:
        """GUI のログ欄にメッセージを追加"""
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
        self.root.update()
    
    def _result_to_gui(self, message: str) -> None:
        """GUI の結果欄にメッセージを追加"""
        self.result_text.config(state=tk.NORMAL)
        self.result_text.insert(tk.END, message + "\n")
        self.result_text.config(state=tk.DISABLED)
    
    def _clear_log(self) -> None:
        """ログをクリア"""
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete("1.0", tk.END)
        self.log_text.config(state=tk.DISABLED)
    
    def _clear_result(self) -> None:
        """結果をクリア"""
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete("1.0", tk.END)
        self.result_text.config(state=tk.DISABLED)
    
    def _browse_folder(self) -> None:
        """フォルダ選択ダイアログを開く"""
        folder = filedialog.askdirectory(title="保存先フォルダを選択")
        if folder:
            self.folder_entry.delete(0, tk.END)
            self.folder_entry.insert(0, folder)
    
    def _load_config_to_gui(self) -> None:
        """設定ファイルから GUI に値を読み込む"""
        self.config_manager.load()
        
        mail_config = self.config_manager.get_mail_config()
        self.server_entry.delete(0, tk.END)
        self.server_entry.insert(0, mail_config['server'])
        
        self.port_entry.delete(0, tk.END)
        self.port_entry.insert(0, mail_config['port'])
        
        self.username_entry.delete(0, tk.END)
        self.username_entry.insert(0, mail_config['username'])
        
        self.security_var.set(mail_config['security'])
        
        filter_config = self.config_manager.get_filter_config()
        self.date_from_entry.delete(0, tk.END)
        self.date_from_entry.insert(0, filter_config['date_from'])
        
        self.date_to_entry.delete(0, tk.END)
        self.date_to_entry.insert(0, filter_config['date_to'])
        
        self.subject_entry.delete(0, tk.END)
        self.subject_entry.insert(0, filter_config['subject_keyword'])
        
        self.attachment_entry.delete(0, tk.END)
        self.attachment_entry.insert(0, filter_config['attachment_keyword'])
        
        save_config = self.config_manager.get_save_config()
        self.folder_entry.delete(0, tk.END)
        self.folder_entry.insert(0, save_config['folder'])
    
    def _load_config(self) -> None:
        """設定読込ボタンのコマンド"""
        self._load_config_to_gui()
        messagebox.showinfo("設定読込", "設定を読み込みました。")
    
    def _save_config(self) -> None:
        """設定保存ボタンのコマンド"""
        self.config_manager.set_mail_config(
            self.server_entry.get(),
            self.port_entry.get(),
            self.username_entry.get(),
            self.security_var.get()
        )
        
        self.config_manager.set_filter_config(
            self.date_from_entry.get(),
            self.date_to_entry.get(),
            self.subject_entry.get(),
            self.attachment_entry.get()
        )
        
        self.config_manager.set_save_config(self.folder_entry.get())
        
        if self.config_manager.save():
            messagebox.showinfo("設定保存", "設定を保存しました。")
        else:
            messagebox.showerror("設定保存", "設定保存に失敗しました。")
    
    def _test_connection(self) -> None:
        """接続テストボタンのコマンド"""
        if self.processing:
            messagebox.showwarning("警告", "処理が実行中です。お待ちください。")
            return
        
        self._clear_log()
        self._log_to_gui("接続テストを開始します...")
        
        def test_conn():
            try:
                port = int(self.port_entry.get())
            except ValueError:
                self._log_to_gui("エラー: ポート番号が正しくありません。")
                return
            
            success, msg = self.mail_client.connect(
                self.server_entry.get(),
                port,
                self.username_entry.get(),
                self.password_entry.get(),
                self.security_var.get()
            )
            
            self._log_to_gui(msg)
            if success:
                messagebox.showinfo("接続テスト", msg)
                self.mail_client.disconnect()
            else:
                messagebox.showerror("接続テスト失敗", msg)
        
        thread = threading.Thread(target=test_conn, daemon=True)
        thread.start()
    
    def _start_execution(self) -> None:
        """実行開始ボタンのコマンド"""
        if self.processing:
            messagebox.showwarning("警告", "処理が実行中です。お待ちください。")
            return
        
        # 入力値チェック
        error_msg = self._validate_inputs()
        if error_msg:
            messagebox.showerror("入力エラー", error_msg)
            return
        
        self._clear_log()
        self._clear_result()
        
        def execute():
            self.processing = True
            try:
                self._log_to_gui("処理を開始します...")
                
                # 入力値を取得（前後の空白を含む状態でデバッグ出力）
                date_from = self.date_from_entry.get()
                date_to = self.date_to_entry.get()
                subject_kw = self.subject_entry.get()
                attach_kw = self.attachment_entry.get()
                save_folder = self.folder_entry.get()
                
                # デバッグ情報をログに出力
                self._log_to_gui("\n【デバッグ情報】---")
                self._log_to_gui(f"開始日: '{date_from}' (長さ: {len(date_from)})")
                self._log_to_gui(f"終了日: '{date_to}' (長さ: {len(date_to)})")
                self._log_to_gui(f"件名KW: '{subject_kw}' (長さ: {len(subject_kw)})")
                self._log_to_gui(f"ファイル名KW: '{attach_kw}' (長さ: {len(attach_kw)})")
                self._log_to_gui(f"保存先: '{save_folder}'")
                self._log_to_gui("【デバッグ情報】---\n")
                
                # パスワード取得
                password = self.password_entry.get()
                if not password:
                    self._log_to_gui("エラー: パスワードを入力してください。")
                    messagebox.showerror("エラー", "パスワードを入力してください。")
                    return
                
                # 接続
                self._log_to_gui("メールサーバーに接続中...")
                try:
                    port = int(self.port_entry.get())
                except ValueError:
                    self._log_to_gui("エラー: ポート番号が正しくありません。")
                    messagebox.showerror("エラー", "ポート番号が正しくありません。")
                    return
                
                success, msg = self.mail_client.connect(
                    self.server_entry.get(),
                    port,
                    self.username_entry.get(),
                    password,
                    self.security_var.get()
                )
                
                if not success:
                    self._log_to_gui(f"接続エラー: {msg}")
                    messagebox.showerror("接続エラー", msg)
                    return
                
                self._log_to_gui("接続成功しました。")
                
                # メール検索と取得
                result = self.mail_client.search_and_fetch(
                    date_from,
                    date_to,
                    subject_kw,
                    attach_kw,
                    save_folder,
                    progress_callback=self._log_to_gui
                )
                
                # 結果表示
                self._display_result(result)
                
                # 完了ダイアログ
                messagebox.showinfo(
                    "処理完了",
                    f"処理が完了しました。\n\n"
                    f"検索対象: {result['total_mails']}件\n"
                    f"一致: {result['matched_mails']}件\n"
                    f"保存: {result['saved_files']}件\n"
                    f"エラー: {result['errors']}件"
                )
                
            except Exception as e:
                error_msg = f"予期しないエラーが発生しました: {str(e)}"
                self._log_to_gui(error_msg)
                messagebox.showerror("エラー", error_msg)
            finally:
                self.mail_client.disconnect()
                self.processing = False
        
        thread = threading.Thread(target=execute, daemon=True)
        thread.start()
    
    def _validate_inputs(self) -> Optional[str]:
        """入力値の妥当性をチェック"""
        # 必須項目チェック
        if not self.server_entry.get().strip():
            return "サーバー名を入力してください。"
        
        if not self.username_entry.get().strip():
            return "ユーザー名を入力してください。"
        
        if not self.date_from_entry.get().strip():
            return "開始日を入力してください。"
        
        if not self.date_to_entry.get().strip():
            return "終了日を入力してください。"
        
        if not self.subject_entry.get().strip():
            return "件名キーワードを入力してください。"
        
        if not self.folder_entry.get().strip():
            return "保存先フォルダを選択してください。"
        
        # 日付形式チェック
        if not validate_date_format(self.date_from_entry.get()):
            return "開始日の形式が正しくありません。(YYYY-MM-DD)"
        
        if not validate_date_format(self.date_to_entry.get()):
            return "終了日の形式が正しくありません。(YYYY-MM-DD)"
        
        # 日付範囲チェック
        if not validate_date_range(self.date_from_entry.get(), self.date_to_entry.get()):
            return "開始日は終了日より前の日付にしてください。"
        
        # ポート番号チェック
        try:
            port = int(self.port_entry.get())
            if port < 1 or port > 65535:
                return "ポート番号は1～65535の範囲で指定してください。"
        except ValueError:
            return "ポート番号は数字で指定してください。"
        
        # 保存先フォルダ作成
        if not ensure_folder_exists(self.folder_entry.get()):
            return f"保存先フォルダを作成できません: {self.folder_entry.get()}"
        
        return None
    
    def _display_result(self, result: dict) -> None:
        """結果をGUI に表示"""
        result_lines = [
            "=== 処理結果 ===",
            f"検索対象メール件数: {result['total_mails']}件",
            f"条件一致メール件数: {result['matched_mails']}件",
            f"保存ファイル件数: {result['saved_files']}件",
            f"エラー件数: {result['errors']}件",
            f"保存先フォルダ: {self.folder_entry.get()}",
        ]
        
        if result['error_list']:
            result_lines.append("\n=== エラー詳細 ===")
            for error in result['error_list'][:10]:  # 最大10件
                result_lines.append(f"・{error}")
        
        for line in result_lines:
            self._result_to_gui(line)

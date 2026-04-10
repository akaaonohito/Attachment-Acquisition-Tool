"""
設定管理モジュール
ini ファイルの読み書き、設定値の管理
"""

import configparser
import os
from typing import Optional, Dict, Any


class ConfigManager:
    """設定ファイルの読み書きを管理するクラス"""
    
    DEFAULT_CONFIG_FILE = "config.ini"
    
    def __init__(self, config_file: str = DEFAULT_CONFIG_FILE):
        """
        初期化
        
        Args:
            config_file: 設定ファイルパス
        """
        self.config_file = config_file
        self.config = configparser.ConfigParser()
        self._initialize_defaults()
    
    def _initialize_defaults(self) -> None:
        """デフォルト値で設定を初期化"""
        if not self.config.sections():
            self.config["mail"] = {
                "server": "",
                "port": "993",
                "username": "",
                "security": "SSL/TLS"
            }
            self.config["filter"] = {
                "date_from": "",
                "date_to": "",
                "subject_keyword": "",
                "attachment_keyword": ""
            }
            self.config["save"] = {
                "folder": ""
            }
    
    def load(self) -> bool:
        """
        設定ファイルから読み込む
        
        Returns:
            成功時True、ファイルがない場合はFalse
        """
        if not os.path.exists(self.config_file):
            self._initialize_defaults()
            return False
        
        try:
            self.config.read(self.config_file, encoding="utf-8")
            self._initialize_defaults()  # 新規セクションを追加
            return True
        except Exception as e:
            print(f"設定ファイル読込エラー: {e}")
            print(f"→ 設定ファイルが壊れています。削除して新規作成します。")
            # 壊れた設定ファイルを削除
            try:
                os.remove(self.config_file)
            except Exception:
                pass
            # デフォルト値で初期化
            self.config = configparser.ConfigParser()
            self._initialize_defaults()
            return False
    
    def save(self) -> bool:
        """
        設定ファイルに保存
        
        Returns:
            成功時True
        """
        try:
            os.makedirs(os.path.dirname(self.config_file) or ".", exist_ok=True)
            with open(self.config_file, "w", encoding="utf-8") as f:
                self.config.write(f)
            return True
        except Exception as e:
            print(f"設定ファイル保存エラー: {e}")
            return False
    
    def get_mail_config(self) -> Dict[str, str]:
        """
        メール接続設定を取得
        
        Returns:
            メール設定の辞書
        """
        return {
            "server": self.config.get("mail", "server", fallback=""),
            "port": self.config.get("mail", "port", fallback="993"),
            "username": self.config.get("mail", "username", fallback=""),
            "security": self.config.get("mail", "security", fallback="SSL/TLS")
        }
    
    def set_mail_config(
        self,
        server: str,
        port: str,
        username: str,
        security: str
    ) -> None:
        """
        メール接続設定を保存
        
        Args:
            server: サーバー名
            port: ポート番号
            username: ユーザー名
            security: セキュリティ設定
        """
        self.config["mail"] = {
            "server": server,
            "port": port,
            "username": username,
            "security": security
        }
    
    def get_filter_config(self) -> Dict[str, str]:
        """
        メール検索フィルタ設定を取得
        
        Returns:
            フィルタ設定の辞書
        """
        return {
            "date_from": self.config.get("filter", "date_from", fallback=""),
            "date_to": self.config.get("filter", "date_to", fallback=""),
            "subject_keyword": self.config.get("filter", "subject_keyword", fallback=""),
            "attachment_keyword": self.config.get("filter", "attachment_keyword", fallback="")
        }
    
    def set_filter_config(
        self,
        date_from: str,
        date_to: str,
        subject_keyword: str,
        attachment_keyword: str
    ) -> None:
        """
        メール検索フィルタ設定を保存
        
        Args:
            date_from: 開始日（YYYY-MM-DD）
            date_to: 終了日（YYYY-MM-DD）
            subject_keyword: 件名キーワード
            attachment_keyword: 添付ファイル名キーワード
        """
        self.config["filter"] = {
            "date_from": date_from,
            "date_to": date_to,
            "subject_keyword": subject_keyword,
            "attachment_keyword": attachment_keyword
        }
    
    def get_save_config(self) -> Dict[str, str]:
        """
        保存フォルダ設定を取得
        
        Returns:
            保存設定の辞書
        """
        return {
            "folder": self.config.get("save", "folder", fallback="")
        }
    
    def set_save_config(self, folder: str) -> None:
        """
        保存フォルダ設定を保存
        
        Args:
            folder: 保存先フォルダパス
        """
        self.config["save"] = {"folder": folder}

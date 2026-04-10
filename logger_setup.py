"""
ログ設定モジュール
アプリケーション全体で統一的なログを出力するための設定
"""

import logging
import os
from logging.handlers import RotatingFileHandler


def setup_logger(log_file: str = "app.log", level=logging.INFO) -> logging.Logger:
    """
    ログの設定を行う
    
    Args:
        log_file: ログファイル名
        level: ログレベル
        
    Returns:
        設定済みのLogger オブジェクト
    """
    logger = logging.getLogger("AppLogger")
    logger.setLevel(level)
    
    # 既にハンドラがある場合はスキップ
    if logger.handlers:
        return logger
    
    # ファイルハンドラの設定（ローテーション対応）
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=1024 * 1024,  # 1MB
        backupCount=3,
        encoding="utf-8"
    )
    file_handler.setLevel(level)
    
    # ストリームハンドラの設定（コンソール出力用）
    stream_handler = logging.StreamHandler()
    stream_handler.setLevel(level)
    
    # フォーマッタの設定
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    file_handler.setFormatter(formatter)
    stream_handler.setFormatter(formatter)
    
    logger.addHandler(file_handler)
    logger.addHandler(stream_handler)
    
    return logger


def get_logger() -> logging.Logger:
    """
    既存のログオブジェクトを取得する
    
    Returns:
        Logger オブジェクト
    """
    return logging.getLogger("AppLogger")

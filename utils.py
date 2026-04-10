"""
ユーティリティ関数モジュール
日付判定、ファイル名処理、検索キーワード処理などの共通ユーティリティ
"""

import os
import re
from datetime import datetime
from pathlib import Path
from typing import Optional


def validate_date_format(date_str: str) -> bool:
    """
    日付形式の妥当性を確認（YYYY-MM-DD形式）
    
    Args:
        date_str: チェック対象の日付文字列
        
    Returns:
        形式が正しい場合True、そうでない場合False
    """
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def validate_date_range(date_from: str, date_to: str) -> bool:
    """
    日付の範囲妥当性を確認（開始日 <= 終了日）
    
    Args:
        date_from: 開始日（YYYY-MM-DD）
        date_to: 終了日（YYYY-MM-DD）
        
    Returns:
        範囲が妥当な場合True
    """
    try:
        start = datetime.strptime(date_from, "%Y-%m-%d")
        end = datetime.strptime(date_to, "%Y-%m-%d")
        return start <= end
    except ValueError:
        return False


def parse_date_for_imap(date_str: str) -> Optional[str]:
    """
    IMAP検索用の日付文字列に変換（DD-Mon-YYYY形式）
    
    Args:
        date_str: 日付文字列（YYYY-MM-DD）
        
    Returns:
        IMAP形式の日付文字列、変換失敗時はNone
    """
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        # IMAP検索フォーマット: DD-Mon-YYYY (例: 15-Mar-2024)
        return dt.strftime("%d-%%s-%Y") % dt.strftime("%b").upper()
    except ValueError:
        return None


def sanitize_filename(filename: str) -> str:
    """
    Windows対応のファイル名に修正
    使用禁止文字を安全な文字に置換
    
    Args:
        filename: 元のファイル名
        
    Returns:
        修正されたファイル名
    """
    # Windows では使用禁止文字: < > : " / \ | ? *
    invalid_chars = r'[<>:"/\\|?*]'
    safe_filename = re.sub(invalid_chars, "_", filename)
    
    # 先頭と末尾の空白やドットを削除
    safe_filename = safe_filename.strip(). strip(".")
    
    return safe_filename


def get_filename_with_serial(folder_path: str, filename: str) -> str:
    """
    ファイル名に必要があれば連番を付与して返す
    
    Args:
        folder_path: 保存先フォルダパス
        filename: 元のファイル名
        
    Returns:
        連番が不要な場合は元のファイル名、必要な場合は _001 などを付与したもの
    """
    target_path = os.path.join(folder_path, filename)
    
    # ファイルが存在しない場合はそのまま返す
    if not os.path.exists(target_path):
        return filename
    
    # ファイル名と拡張子に分割
    name_without_ext, ext = os.path.splitext(filename)
    
    # 連番を試す
    for i in range(1, 1000):
        serial_filename = f"{name_without_ext}_{i:03d}{ext}"
        serial_path = os.path.join(folder_path, serial_filename)
        if not os.path.exists(serial_path):
            return serial_filename
    
    # 999まで試してダメなら元のファイル名に_final を付与
    return f"{name_without_ext}_final{ext}"


def match_keyword(text: str, keyword: str) -> bool:
    """
    テキストとキーワードの部分一致を判定（大文字小文字不問）
    
    Args:
        text: 対象テキスト
        keyword: キーワード
        
    Returns:
        部分一致している場合True
    """
    if not keyword or not keyword.strip():
        return True
    
    text_lower = (text or "").lower().strip()
    keyword_lower = keyword.lower().strip()
    
    return keyword_lower in text_lower


def ensure_folder_exists(folder_path: str) -> bool:
    """
    フォルダが存在することを確認、なければ作成
    
    Args:
        folder_path: フォルダパス
        
    Returns:
        成功時True、失敗時False
    """
    try:
        Path(folder_path).mkdir(parents=True, exist_ok=True)
        return True
    except Exception:
        return False

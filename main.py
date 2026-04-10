"""
入金管理表 添付取得ツール
メール添付ファイル(xlsx)を一括取得するGUIアプリケーション
"""

import tkinter as tk
import sys
from logger_setup import setup_logger
from gui import MailAppGUI


def main():
    """アプリケーションのエントリーポイント"""
    
    # ログ設定
    setup_logger("app.log")
    
    # ルートウィンドウの作成
    root = tk.Tk()
    
    # GUI の作成と実行
    app = MailAppGUI(root)
    
    root.mainloop()


if __name__ == "__main__":
    main()

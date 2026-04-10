@echo off
REM Pythonでアプリケーションを実行するバッチスクリプト
REM ダブルクリック実行で簡単に起動できます

echo 入金管理表 添付取得ツールを起動します...
python main.py

if %errorlevel% neq 0 (
    echo.
    echo エラーが発生しました。
    echo システムの確認:
    echo 1. Pythonがインストールされているか確認してください
    echo 2. 実行ファイルが同じフォルダに存在するか確認してください
    echo.
    pause
)

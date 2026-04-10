@echo off
REM PyInstaller で exeファイルをビルドするバッチスクリプト
REM このスクリプトを実行することで、簡単に .exe ファイルが生成されます
REM
REM 前提: PyInstaller がインストールされていること
REM       pip install pyinstaller

echo.
echo ========================================
echo 入金管理表 添付取得ツール ビルドスクリプト
echo ========================================
echo.

REM PyInstaller がインストールされているか確認
where pyinstaller >nul 2>nul
if %errorlevel% neq 0 (
    echo エラー: PyInstaller がインストールされていません。
    echo 以下のコマンドでインストールしてください:
    echo.
    echo   pip install pyinstaller
    echo.
    pause
    exit /b 1
)

echo PyInstaller でビルドを開始します...
echo.

REM ビルド実行
REM オプション:
REM   --onefile: 1つのexeファイルにまとめる
REM   --windowed: コンソールウィンドウを表示しない
REM   --name: exeファイル名
REM   --distpath: 出力先（dist フォルダ）

pyinstaller --onefile --windowed --name "入金管理表 添付取得ツール" --distpath dist --specpath build --buildpath build main.py

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo ビルド完了！
    echo ========================================
    echo.
    echo 生成されたファイル:
    echo   dist\入金管理表 添付取得ツール.exe
    echo.
    echo このexeファイルを配布できます。
    echo ユーザーがダブルクリックして実行します。
    echo.
    
    REM dist フォルダを開く
    if exist dist (
        echo dist フォルダを開きます...
        start "" dist
    )
    
) else (
    echo.
    echo ========================================
    echo ビルド失敗
    echo ========================================
    echo.
    echo エラーが発生しました。
    echo 上記のメッセージを確認してください。
    echo.
)

pause

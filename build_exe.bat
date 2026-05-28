pip install pyinstaller
pyinstaller --noconfirm --onedir --windowed --icon "icon.ico" --name "CaptureTranslator" --add-data "config.json;." --add-data "icon.ico;." "main.py"
echo 빌드가 완료되었습니다. dist 폴더의 CaptureTranslator 폴더 내 CaptureTranslator.exe 를 확인하세요!
pause

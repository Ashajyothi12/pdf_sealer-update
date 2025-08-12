@echo off
echo Building PDF Sealer v2.0...
pyinstaller --onefile --windowed --add-data "seals;seals" --icon=app.ico src\main.py -n PDFSealer
echo Build completed! Check the dist\ folder.
pause

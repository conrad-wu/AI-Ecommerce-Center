@echo off
setlocal
pip install -r requirements.txt
if errorlevel 1 (
  echo Dependency installation failed.
  pause
  exit /b 1
)

rem Bundle only the read-only product library, not a local products.db.
rem Templates are bundled so PSD/template helpers work in the packaged app.
pyinstaller --noconfirm --clean --onefile --windowed ^
  --name "AI Ecommerce Center" ^
  --add-data "data\product_library.json;data" ^
  --add-data "templates;templates" ^
  desktop_app.py
if errorlevel 1 (
  echo Build failed.
  pause
  exit /b 1
)

echo.
echo Build complete: dist\AI Ecommerce Center.exe
pause

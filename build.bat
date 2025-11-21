@echo off
echo ========================================
echo ARC Raiders Shop 打包脚本
echo ========================================
echo.

echo [1/3] 检查 PyInstaller...
python -c "import PyInstaller" 2>nul
if errorlevel 1 (
    echo PyInstaller 未安装，正在安装...
    pip install pyinstaller
)

echo.
echo [2/3] 开始打包...
pyinstaller build.spec

echo.
echo [3/3] 打包完成！
echo.
echo 可执行文件位置: dist\ARC_Raiders_Shop.exe
echo.
echo 按任意键退出...
pause >nul



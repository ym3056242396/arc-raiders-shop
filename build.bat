@echo off
echo ========================================
echo ARC Raiders Shop 打包脚本
echo ========================================
echo.

echo [1/4] 检查 PyInstaller...
python -c "import PyInstaller" 2>nul
if errorlevel 1 (
    echo PyInstaller 未安装，正在安装...
    pip install pyinstaller
)

echo.
echo [2/4] 清理旧文件...
if exist dist rmdir /s /q dist
if exist build rmdir /s /q build
echo 清理完成！

echo.
echo [3/4] 开始打包（使用 --clean 参数）...
pyinstaller build.spec --clean

echo.
echo [4/4] 打包完成！
echo.
echo 可执行文件位置: dist\ARC_Raiders_Shop.exe
echo.
echo 按任意键退出...
pause >nul



# ARC Raiders Shop 打包脚本 (PowerShell)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "ARC Raiders Shop 打包脚本" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "[1/4] 检查 PyInstaller..." -ForegroundColor Yellow
$checkResult = & python -c "import PyInstaller" 2>&1
if ($?) {
    Write-Host "PyInstaller 已安装" -ForegroundColor Green
} else {
    Write-Host "PyInstaller 未安装，正在安装..." -ForegroundColor Yellow
    pip install pyinstaller
}

Write-Host ""
Write-Host "[2/4] 清理旧文件..." -ForegroundColor Yellow
if (Test-Path "dist") { Remove-Item -Recurse -Force "dist" -ErrorAction SilentlyContinue }
if (Test-Path "build") { Remove-Item -Recurse -Force "build" -ErrorAction SilentlyContinue }
Write-Host "清理完成！" -ForegroundColor Green

Write-Host ""
Write-Host "[3/4] 开始打包（使用 --clean 参数）..." -ForegroundColor Yellow
pyinstaller build.spec --clean

Write-Host ""
Write-Host "[4/4] 打包完成！" -ForegroundColor Green
Write-Host ""
Write-Host "可执行文件位置: dist\ARC_Raiders_Shop.exe" -ForegroundColor Cyan
Write-Host ""
Write-Host "按任意键退出..." -ForegroundColor Gray
Read-Host

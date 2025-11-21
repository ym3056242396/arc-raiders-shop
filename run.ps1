# PowerShell 启动脚本
Write-Host "正在启动 ARC Raiders Shop..." -ForegroundColor Green
Write-Host ""
python app.py
Write-Host ""
Write-Host "按任意键退出..." -ForegroundColor Yellow
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")



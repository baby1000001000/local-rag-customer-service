# Windows 一键暂停：停掉客服和 Ollama，释放显存和内存
# 用法：.\stop.ps1
# 停掉后显卡/内存完全释放，不影响打游戏或跑其他软件；下次 .\start.ps1 即可恢复，
# 资料库 chroma_db 还在，不用重建索引。

# 1. 停客服服务（占用 8000 端口的进程）
$conn = Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue
if ($conn) {
    $conn | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue }
    Write-Host "客服服务已停止"
}

# 2. 停 Ollama（释放显存里的模型）
Get-Process ollama* -ErrorAction SilentlyContinue | Stop-Process -Force
Write-Host "Ollama 已停止，显存已释放"

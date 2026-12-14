# Windows 一键启动：Ollama（GPU 推理）+ 客服服务
# 用法：在项目根目录右键“使用 PowerShell 运行”，或终端执行 .\start.ps1
# 前提：已安装 Ollama for Windows、Python，并 pip install -r requirements.txt

# 1. 启动 Ollama（已在运行则跳过）
if (-not (Get-Process ollama -ErrorAction SilentlyContinue)) {
    Start-Process ollama -ArgumentList "serve" -WindowStyle Hidden
    Start-Sleep -Seconds 3
    Write-Host "Ollama 已启动"
} else {
    Write-Host "Ollama 已在运行"
}

# 2. 首次使用先建索引（chroma_db 不存在时）
if (-not (Test-Path "chroma_db")) {
    Write-Host "首次运行，正在建索引..."
    python -m scripts.ingest
}

# 3. 启动客服服务（Ctrl+C 停止）
Write-Host "客服启动中，浏览器打开 http://127.0.0.1:8000"
python -m app.main

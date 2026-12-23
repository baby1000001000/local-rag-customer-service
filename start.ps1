# Windows 一键启动（修复版）：先自检，再启动，首次失败不会留下坏索引
# 用法：在项目根目录执行 .\start.ps1
# 前提：已安装 Ollama for Windows 和 Python；模型和依赖缺失时本脚本会补齐/提示

$ErrorActionPreference = "Stop"

# 1. 自检：ollama 和 python 命令在不在
if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) {
    Write-Host "没找到 Ollama，请先安装 Ollama for Windows 再运行本脚本。" -ForegroundColor Red
    exit 1
}
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "没找到 Python，请先安装 Python（勾选 Add to PATH）再运行本脚本。" -ForegroundColor Red
    exit 1
}

# 2. 启动 Ollama（已在运行则跳过），并等它真正能响应再往下走
if (-not (Get-Process ollama -ErrorAction SilentlyContinue)) {
    Start-Process ollama -ArgumentList "serve" -WindowStyle Hidden
    Write-Host "Ollama 启动中..."
}
$ready = $false
for ($i = 0; $i -lt 30; $i++) {
    try {
        Invoke-RestMethod -Uri "http://127.0.0.1:11434/api/tags" -TimeoutSec 2 | Out-Null
        $ready = $true; break
    } catch { Start-Sleep -Seconds 1 }
}
if (-not $ready) {
    Write-Host "Ollama 30 秒内没响应，请手动打开 Ollama 后重试。" -ForegroundColor Red
    exit 1
}
Write-Host "Ollama 已就绪"

# 3. 自检模型：缺哪个自动下载哪个（首次下载需要几分钟，只下一次）
$installed = (Invoke-RestMethod -Uri "http://127.0.0.1:11434/api/tags").models.name
foreach ($model in @("qwen2.5:7b", "bge-m3")) {
    if ($installed -notcontains $model -and $installed -notcontains "$model`:latest") {
        Write-Host "首次使用，正在下载模型 $model（只下一次）..."
        ollama pull $model
        if ($LASTEXITCODE -ne 0) { Write-Host "模型 $model 下载失败，检查网络后重试。" -ForegroundColor Red; exit 1 }
    }
}

# 4. 自检 Python 依赖：缺失就自动安装
python -c "import fastapi, uvicorn, chromadb, requests" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "正在安装 Python 依赖..."
    python -m pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) { Write-Host "依赖安装失败，把上面的报错发给 Muse。" -ForegroundColor Red; exit 1 }
}

# 5. 建索引：用完成标记判断，不用文件夹判断
#    旧版的坑：ingest 中途失败也会留下 chroma_db 文件夹，下次启动误以为建好了直接跳过
#    改了 docs/ 资料后想重建：删掉 .ingest-ok 再运行本脚本，或直接 python -m scripts.ingest
if (-not (Test-Path ".ingest-ok")) {
    Write-Host "正在建索引..."
    python -m scripts.ingest
    if ($LASTEXITCODE -ne 0) {
        Write-Host "建索引失败，把上面的报错发给 Muse。修好后重跑本脚本即可，不会留下坏索引。" -ForegroundColor Red
        exit 1
    }
    New-Item -ItemType File ".ingest-ok" | Out-Null
}

# 6. 启动客服服务（Ctrl+C 停止；想完全暂停用 .\stop.ps1）
Write-Host "客服启动中，浏览器打开 http://127.0.0.1:8000 ，试着问：能退货吗"
python -m app.main

# 启动后端：MySQL + 迁移 + API（后台常驻，关掉终端也不会停）
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

docker compose up -d
.\.venv\Scripts\alembic.exe upgrade head

$logs = Join-Path $PSScriptRoot "logs"
New-Item -ItemType Directory -Force -Path $logs | Out-Null
$p = Start-Process -FilePath "$PSScriptRoot\.venv\Scripts\python.exe" `
    -ArgumentList "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000" `
    -WorkingDirectory $PSScriptRoot `
    -RedirectStandardOutput "$logs\uvicorn.out.log" `
    -RedirectStandardError "$logs\uvicorn.err.log" `
    -WindowStyle Hidden -PassThru

Write-Host "后端已启动 pid=$($p.Id)"
Write-Host "接口文档：http://127.0.0.1:8000/docs"
Write-Host "局域网访问：http://<本机局域网IP>:8000/docs （首次会弹防火墙，允许即可）"

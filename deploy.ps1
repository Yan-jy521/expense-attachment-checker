# 一键启动：Docker → MySQL(healthy) → 迁移 → 构建前端(如缺失) → uvicorn(如未运行) → 健康检查
# 用法：右键“使用 PowerShell 运行”，或放进启动项/任务计划程序实现开机自启。
param(
    [int]$Port = 8000,
    [switch]$SkipFrontendBuild
)

$ErrorActionPreference = "Continue"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

function Write-Step($msg) { Write-Host "==> $msg" -ForegroundColor Cyan }
function Fail($msg) { Write-Host "[失败] $msg" -ForegroundColor Red; exit 1 }

# 1. Docker 引擎
Write-Step "检查 Docker"
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) { Fail "未找到 docker 命令" }
docker version *> $null
if ($LASTEXITCODE -ne 0) {
    $desktop = "C:\Program Files\Docker\Docker\Docker Desktop.exe"
    if (-not (Test-Path $desktop)) { Fail "Docker 未运行，且找不到 Docker Desktop.exe" }
    Write-Host "    启动 Docker Desktop ..."
    Start-Process $desktop | Out-Null
    $deadline = (Get-Date).AddSeconds(180)
    while ((Get-Date) -lt $deadline) {
        Start-Sleep -Seconds 5
        docker version *> $null
        if ($LASTEXITCODE -eq 0) { break }
    }
    if ($LASTEXITCODE -ne 0) { Fail "Docker 引擎在 180 秒内未就绪" }
}

# 2. MySQL
Write-Step "启动 MySQL 容器"
docker compose up -d
if ($LASTEXITCODE -ne 0) { Fail "docker compose up 失败" }
$deadline = (Get-Date).AddSeconds(120)
while ((Get-Date) -lt $deadline) {
    $status = docker inspect -f "{{.State.Health.Status}}" expense-mysql 2>$null
    if ($status -eq "healthy") { break }
    Start-Sleep -Seconds 3
}
if ($status -ne "healthy") { Fail "MySQL 未在 120 秒内 healthy（当前: $status）" }

# 3. 数据库迁移
Write-Step "执行数据库迁移"
Push-Location "$Root\backend"
& ".\.venv\Scripts\python.exe" -m alembic upgrade head
$alembicExit = $LASTEXITCODE
Pop-Location
if ($alembicExit -ne 0) { Fail "alembic upgrade head 失败" }

# 4. 前端构建（dist 缺失时才构建）
if (-not $SkipFrontendBuild -and -not (Test-Path "$Root\frontend\dist\index.html")) {
    Write-Step "构建前端"
    Push-Location "$Root\frontend"
    npm run build
    $buildExit = $LASTEXITCODE
    Pop-Location
    if ($buildExit -ne 0) { Fail "前端构建失败" }
}

# 5. 后端服务
Write-Step "启动后端服务 :$Port"
$listener = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
if ($listener) {
    Write-Host "    端口 $Port 已被占用（PID $($listener.OwningProcess)），跳过启动"
} else {
    Push-Location "$Root\backend"
    Start-Process -FilePath ".\.venv\Scripts\python.exe" `
        -ArgumentList "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "$Port" `
        -RedirectStandardOutput "uvicorn.out.log" -RedirectStandardError "uvicorn.err.log" `
        -WindowStyle Hidden
    Pop-Location
    $deadline = (Get-Date).AddSeconds(60)
    while ((Get-Date) -lt $deadline) {
        Start-Sleep -Seconds 2
        try { $health = (Invoke-RestMethod "http://127.0.0.1:$Port/api/health" -TimeoutSec 2).status } catch { $health = $null }
        if ($health -eq "ok") { break }
    }
    if ($health -ne "ok") { Fail "后端未在 60 秒内就绪，查看 backend\uvicorn.err.log" }
}

Write-Step "完成"
$route = Get-NetRoute -DestinationPrefix "0.0.0.0/0" -ErrorAction SilentlyContinue | Sort-Object RouteMetric | Select-Object -First 1
$ip = $null
if ($route) { $ip = (@(Get-NetIPAddress -InterfaceIndex $route.ifIndex -AddressFamily IPv4 -ErrorAction SilentlyContinue) | Select-Object -First 1).IPAddress }
Write-Host "    财务端: http://127.0.0.1:$Port/"
if ($ip) { Write-Host "    局域网: http://$($ip):$Port/  （需放行防火墙 $Port 入站）" }

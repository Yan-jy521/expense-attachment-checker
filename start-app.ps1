# 报销自查 · 一键启动
# 平时不常驻：点击桌面「报销自查」时才启动 Docker Desktop、数据库容器和应用服务，然后打开浏览器。
param([switch]$NoBrowser)

$ErrorActionPreference = 'Continue'
$root = $PSScriptRoot
$backend = Join-Path $root 'backend'
$composeFile = Join-Path $root 'docker-compose.yml'
$url = 'http://127.0.0.1:8000/'
$healthUrl = 'http://127.0.0.1:8000/api/health'

function Show-Step([string]$message) {
    Write-Host "  $message" -ForegroundColor Cyan
}

function Show-Fail([string]$message) {
    Write-Host ""
    Write-Host "  [失败] $message" -ForegroundColor Red
    Write-Host ""
    Read-Host "按回车关闭窗口"
    exit 1
}

function Test-AppHealth {
    try {
        $resp = Invoke-WebRequest -Uri $healthUrl -UseBasicParsing -TimeoutSec 2
        return ($resp.StatusCode -eq 200)
    } catch {
        return $false
    }
}

function Test-DockerEngine {
    cmd /c "docker version --format {{.Server.Version}} >nul 2>&1"
    return ($LASTEXITCODE -eq 0)
}

function Open-App {
    Start-Process $url
}

function Show-Addresses {
    $lanIp = $null
    try {
        $route = Get-NetRoute -DestinationPrefix '0.0.0.0/0' -ErrorAction Stop | Sort-Object RouteMetric | Select-Object -First 1
        $lanIp = (Get-NetIPAddress -InterfaceIndex $route.ifIndex -AddressFamily IPv4 -ErrorAction Stop | Select-Object -First 1).IPAddress
    } catch { }
    Write-Host ""
    Write-Host "  电脑访问：http://127.0.0.1:8000/" -ForegroundColor Gray
    if ($lanIp) {
        Write-Host ("  手机访问：http://{0}:8000/   （员工链接：http://{0}:8000/p/<员工token>）" -f $lanIp) -ForegroundColor Gray
        Write-Host "  提示：手机需与电脑连同一个 Wi-Fi；IP 由路由器分配，换网后可能变化。" -ForegroundColor DarkGray
    }
    Write-Host ""
}

Write-Host ""
Write-Host "  报销附件自查" -ForegroundColor White
Write-Host "  ----------------" -ForegroundColor DarkGray

# 1. 服务已经在跑：直接打开
if (Test-AppHealth) {
    Show-Step "服务已在运行，直接打开。"
    Show-Addresses
    if (-not $NoBrowser) { Open-App }
    Start-Sleep -Seconds 2
    exit 0
}

# 2. Docker 引擎
if (-not (Test-DockerEngine)) {
    Show-Step "启动 Docker Desktop（首次打开约需 1 分钟）..."
    $dockerExe = 'C:\Program Files\Docker\Docker\Docker Desktop.exe'
    if (-not (Test-Path $dockerExe)) { Show-Fail "找不到 Docker Desktop：$dockerExe" }
    Start-Process -FilePath $dockerExe
    $deadline = (Get-Date).AddSeconds(180)
    while ((Get-Date) -lt $deadline) {
        Start-Sleep -Seconds 3
        if (Test-DockerEngine) { break }
    }
    if (-not (Test-DockerEngine)) { Show-Fail "Docker 引擎 180 秒内未就绪，请稍后重试。" }
}

# 3. 数据库容器（compose up 幂等：已在运行则直接返回）
Show-Step "启动数据库容器 expense-mysql ..."
cmd /c "docker compose --project-directory ""$root"" -f ""$composeFile"" up -d >nul 2>&1"

$deadline = (Get-Date).AddSeconds(180)
$healthy = $false
while ((Get-Date) -lt $deadline) {
    Start-Sleep -Seconds 2
    $status = (cmd /c "docker inspect --format {{.State.Health.Status}} expense-mysql 2>nul") 2>$null
    if ($status -eq 'healthy') { $healthy = $true; break }
}
if (-not $healthy) { Show-Fail "数据库容器未在 180 秒内就绪。" }

# 4. 应用服务（8000 已在监听则不重复启动）
$listening = Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue
if (-not $listening) {
    Show-Step "启动应用服务 ..."
    $python = Join-Path $backend '.venv\Scripts\python.exe'
    if (-not (Test-Path $python)) { Show-Fail "找不到 Python 虚拟环境：$python" }
    $outLog = Join-Path $backend 'uvicorn.out.log'
    $errLog = Join-Path $backend 'uvicorn.err.log'
    Start-Process -FilePath $python `
        -ArgumentList '-m', 'uvicorn', 'app.main:app', '--host', '0.0.0.0', '--port', '8000' `
        -WorkingDirectory $backend `
        -WindowStyle Hidden `
        -RedirectStandardOutput $outLog `
        -RedirectStandardError $errLog
}

$deadline = (Get-Date).AddSeconds(90)
while ((Get-Date) -lt $deadline) {
    Start-Sleep -Seconds 2
    if (Test-AppHealth) { break }
}
if (-not (Test-AppHealth)) { Show-Fail "应用服务未在 90 秒内就绪，请看 $backend\uvicorn.err.log" }

# 5. 打开浏览器
Show-Step "就绪，正在打开浏览器。"
Show-Addresses
if (-not $NoBrowser) { Open-App }
Start-Sleep -Seconds 2

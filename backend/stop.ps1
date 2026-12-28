# 停止后端（按 8000 端口找进程）
$ErrorActionPreference = "SilentlyContinue"
$conns = Get-NetTCPConnection -LocalPort 8000 -State Listen
if (-not $conns) {
    Write-Host "8000 端口没有服务在跑"
    return
}
foreach ($c in $conns) {
    Stop-Process -Id $c.OwningProcess -Force
    Write-Host "已停止 pid=$($c.OwningProcess)"
}

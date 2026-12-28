# 注册每日 02:00 的备份计划任务（报销自查-每日备份）
$ErrorActionPreference = "Stop"

$script = Join-Path (Split-Path -Parent $PSScriptRoot) "scripts\backup.ps1"
$action = "powershell.exe -NoProfile -ExecutionPolicy Bypass -File `"$script`""
schtasks /Create /TN "报销自查-每日备份" /TR $action /SC DAILY /ST 02:00 /F
Write-Host "已注册计划任务：报销自查-每日备份（每日 02:00）"
Write-Host "查看：schtasks /Query /TN `"报销自查-每日备份`""
Write-Host "删除：schtasks /Delete /TN `"报销自查-每日备份`" /F"

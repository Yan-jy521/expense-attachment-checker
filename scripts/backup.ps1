# 备份 expense 库：mysqldump -> zip，保留 14 天
# 用法：powershell -NoProfile -ExecutionPolicy Bypass -File scripts\backup.ps1
$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$dir = Join-Path $root "backups"
New-Item -ItemType Directory -Force -Path $dir | Out-Null

$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$sql = Join-Path $env:TEMP "expense-$stamp.sql"
$zip = Join-Path $dir "expense-$stamp.zip"

docker exec expense-mysql mysqldump -uapp -papp --single-transaction --no-tablespaces --routines --set-gtid-purged=OFF expense |
    Out-File -FilePath $sql -Encoding utf8
if (-not (Test-Path $sql) -or (Get-Item $sql).Length -lt 1000) {
    throw "dump 文件异常：$sql"
}
if (-not (Select-String -Path $sql -Pattern "INSERT INTO" -Quiet)) {
    throw "dump 内容缺少 INSERT，备份不完整：$sql"
}

Compress-Archive -Path $sql -DestinationPath $zip -Force
Remove-Item $sql -Force

Get-ChildItem $dir -Filter "expense-*.zip" |
    Where-Object { $_.LastWriteTime -lt (Get-Date).AddDays(-14) } |
    Remove-Item -Force

Write-Host "备份完成：$zip"

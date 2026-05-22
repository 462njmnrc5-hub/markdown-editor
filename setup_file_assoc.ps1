# Markdown 编辑器 - 设置 .md 文件关联（当前用户，无需管理员）
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$appPath = Join-Path $scriptDir "dist\MarkdownEditor.exe"
$appPath = (Get-Item $appPath).FullName -replace '\\', '\\'
$progId = "MarkdownEditor.Document.md"

Write-Host "Markdown 编辑器文件关联设置" -ForegroundColor Cyan
Write-Host "程序: $appPath"
Write-Host ""

# .md 扩展名
New-Item -Path "HKCU:\Software\Classes\.md" -Force | Out-Null
Set-ItemProperty -Path "HKCU:\Software\Classes\.md" -Name "(default)" -Value $progId
Write-Host "[OK] .md -> $progId"

# .markdown 扩展名
New-Item -Path "HKCU:\Software\Classes\.markdown" -Force | Out-Null
Set-ItemProperty -Path "HKCU:\Software\Classes\.markdown" -Name "(default)" -Value $progId
Write-Host "[OK] .markdown -> $progId"

# ProgID
New-Item -Path "HKCU:\Software\Classes\$progId" -Force | Out-Null
Set-ItemProperty -Path "HKCU:\Software\Classes\$progId" -Name "(default)" -Value "Markdown Document"

# 图标
New-Item -Path "HKCU:\Software\Classes\$progId\DefaultIcon" -Force | Out-Null
Set-ItemProperty -Path "HKCU:\Software\Classes\$progId\DefaultIcon" -Name "(default)" -Value "`"$appPath`",0"

# 打开命令
New-Item -Path "HKCU:\Software\Classes\$progId\shell\open\command" -Force | Out-Null
Set-ItemProperty -Path "HKCU:\Software\Classes\$progId\shell\open\command" -Name "(default)" -Value "`"$appPath`" `"%1`""

Write-Host "[OK] 注册表写入完成"
Write-Host ""
Write-Host "设置完成! 现在 .md 文件可以右键 -> 打开方式 -> MarkdownEditor 打开。" -ForegroundColor Green

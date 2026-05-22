@echo off
:: Markdown 编辑器 - 设置 .md 文件关联
:: 需要以管理员身份运行

set "APP_PATH=%~dp0dist\MarkdownEditor.exe"
set "PROGID=MarkdownEditor.Document.md"

echo 正在设置 Markdown 编辑器文件关联...
echo 程序路径: %APP_PATH%

:: .md 文件关联
reg add "HKEY_CLASSES_ROOT\.md" /ve /d "%PROGID%" /f
reg add "HKEY_CLASSES_ROOT\.md" /v "PerceivedType" /d "text" /f
reg add "HKEY_CLASSES_ROOT\.markdown" /ve /d "%PROGID%" /f

:: ProgID 设置
reg add "HKEY_CLASSES_ROOT\%PROGID%" /ve /d "Markdown Document" /f
reg add "HKEY_CLASSES_ROOT\%PROGID%\DefaultIcon" /ve /d "\"%APP_PATH%\",0" /f
reg add "HKEY_CLASSES_ROOT\%PROGID%\shell\open\command" /ve /d "\"%APP_PATH%\" \"%%1\"" /f

echo.
echo 设置完成！现在 .md 文件将默认用 MarkdownEditor 打开。
echo 如果未生效，可能需要注销或重启资源管理器。

pause

"""
设置 .md /.markdown 文件关联 (当前用户, 无需管理员)
运行: python setup_file_assoc.py
"""
import os
import sys
import winreg

EXE_PATH = r"C:\temp\MarkdownEditor\main.exe"
PROGID = "MarkdownEditor.Document.md"
APP_NAME = "MarkdownEditor-main.exe"

if not os.path.isfile(EXE_PATH):
    print(f"[错误] 找不到程序: {EXE_PATH}")
    sys.exit(1)

print(f"程序路径: {EXE_PATH}")
print()

def set_reg(hkey, path, name, value):
    key = winreg.CreateKey(hkey, path)
    winreg.SetValueEx(key, name, 0, winreg.REG_SZ, value)
    winreg.CloseKey(key)

# 1. 文件类型关联 (.md / .markdown)
for ext in [".md", ".markdown"]:
    set_reg(winreg.HKEY_CURRENT_USER, rf"Software\Classes\{ext}", "", PROGID)
    set_reg(winreg.HKEY_CURRENT_USER, rf"Software\Classes\{ext}", "PerceivedType", "text")
    print(f"[OK] {ext} -> {PROGID}")

# 2. ProgID 描述
set_reg(winreg.HKEY_CURRENT_USER, rf"Software\Classes\{PROGID}", "", "Markdown Document")
set_reg(winreg.HKEY_CURRENT_USER, rf"Software\Classes\{PROGID}\DefaultIcon", "", f'"{EXE_PATH}",0')
set_reg(winreg.HKEY_CURRENT_USER, rf"Software\Classes\{PROGID}\shell\open\command", "", f'"{EXE_PATH}" "%1"')
print(f"[OK] ProgID: {PROGID}")

# 3. 注册到 "打开方式" 列表
app_reg_path = rf"Software\Classes\Applications\{APP_NAME}"
set_reg(winreg.HKEY_CURRENT_USER, app_reg_path, "", "Markdown Editor")
set_reg(winreg.HKEY_CURRENT_USER, rf"{app_reg_path}\DefaultIcon", "", f'"{EXE_PATH}",0')
set_reg(winreg.HKEY_CURRENT_USER, rf"{app_reg_path}\shell\open\command", "", f'"{EXE_PATH}" "%1"')

# 4. 支持的文件类型
set_reg(winreg.HKEY_CURRENT_USER, rf"{app_reg_path}\SupportedTypes", ".md", "")
set_reg(winreg.HKEY_CURRENT_USER, rf"{app_reg_path}\SupportedTypes", ".markdown", "")
set_reg(winreg.HKEY_CURRENT_USER, rf"{app_reg_path}\SupportedTypes", ".txt", "")
print(f"[OK] 已注册到'打开方式'列表")

# 5. 设置为 .md 默认打开程序 (可选)
set_reg(winreg.HKEY_CURRENT_USER, rf"Software\Classes\.md\OpenWithProgids", PROGID, "")
set_reg(winreg.HKEY_CURRENT_USER, rf"Software\Classes\.markdown\OpenWithProgids", PROGID, "")

print()
print("设置完成!")
print("现在右键 .md 文件 -> 打开方式 -> 可以选择 MarkdownEditor")
print("要设为默认程序: 右键 .md 文件 -> 打开方式 -> 选择其他应用 -> 勾选'始终使用此应用'")

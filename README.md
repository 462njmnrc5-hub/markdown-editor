# Markdown 桌面编辑器

基于 Python + PyQt5 开发的 Windows 桌面 Markdown 编辑器。

## 功能特性

- **实时预览** — 编辑时右侧同步渲染
- **语法高亮** — 编辑区 Markdown 语法着色
- **行号显示** — 左侧行号栏，当前行高亮
- **文件操作** — 新建 / 打开 / 保存 / 另存为
- **导出 HTML** — 一键导出完整 HTML 文件
- **快捷插入** — 加粗、斜体、代码块、表格等
- **自动保存** — 每 60 秒自动保存到当前文件
- **视图切换** — 仅编辑 / 并排 / 仅预览（Ctrl+1/2/3）
- **字体缩放** — Ctrl+= 放大，Ctrl+- 缩小

## 快速启动

### 方法一：双击运行（推荐）
双击 `run.bat`，自动安装依赖并启动。

### 方法二：手动安装
```bash
pip install -r requirements.txt
python main.py
```

## 系统要求

- Windows 10 / 11
- Python 3.8+

## 快捷键

| 快捷键 | 功能 |
|--------|------|
| Ctrl+N | 新建 |
| Ctrl+O | 打开 |
| Ctrl+S | 保存 |
| Ctrl+Shift+S | 另存为 |
| Ctrl+E | 导出 HTML |
| Ctrl+B | 加粗 |
| Ctrl+I | 斜体 |
| Ctrl+1 | 仅编辑器 |
| Ctrl+2 | 并排显示 |
| Ctrl+3 | 仅预览 |
| Ctrl+= | 放大字体 |
| Ctrl+- | 缩小字体 |

## 文件结构

```
markdown-editor/
├── main.py           # 程序入口
├── editor_window.py  # 主窗口（菜单、工具栏、布局）
├── editor_widget.py  # 编辑器（语法高亮、行号）
├── preview_widget.py # 预览面板（HTML 渲染）
├── requirements.txt  # 依赖列表
├── run.bat           # 一键启动脚本
└── README.md         # 本文档
```

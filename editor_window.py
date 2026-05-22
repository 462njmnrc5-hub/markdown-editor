"""
主窗口 - 包含菜单栏、工具栏、编辑器与预览面板
"""

import os
from PyQt5.QtWidgets import (
    QMainWindow, QSplitter, QAction, QFileDialog,
    QMessageBox, QToolBar, QStatusBar, QLabel, QWidget, QShortcut
)
from PyQt5.QtCore import Qt, QTimer, QSize
from PyQt5.QtGui import QIcon, QKeySequence, QFont

from editor_widget import MarkdownEditor
from preview_widget import PreviewWidget


class EditorWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.current_file = None
        self.is_modified = False

        self._init_ui()
        self._init_menu()
        self._init_toolbar()
        self._init_statusbar()
        self._connect_signals()

        # 自动保存定时器（每 60 秒）
        self._autosave_timer = QTimer()
        self._autosave_timer.timeout.connect(self._autosave)
        self._autosave_timer.start(60000)

        self.setWindowTitle("Markdown 编辑器")
        self.resize(1280, 800)
        self._apply_theme()

    # ──────────────── UI 初始化 ────────────────

    def _init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        from PyQt5.QtWidgets import QVBoxLayout
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.splitter = QSplitter(Qt.Horizontal)
        self.editor = MarkdownEditor()
        self.preview = PreviewWidget()

        self.splitter.addWidget(self.editor)
        self.splitter.addWidget(self.preview)
        self.splitter.setSizes([640, 640])
        self.splitter.setHandleWidth(2)

        layout.addWidget(self.splitter)

    def _init_menu(self):
        mb = self.menuBar()

        # 文件菜单
        file_menu = mb.addMenu("文件(&F)")
        self._add_action(file_menu, "新建(&N)", self.new_file, "Ctrl+N")
        self._add_action(file_menu, "打开(&O)…", self.open_file_dialog, "Ctrl+O")
        file_menu.addSeparator()
        self._add_action(file_menu, "保存(&S)", self.save_file, "Ctrl+S")
        self._add_action(file_menu, "另存为(&A)…", self.save_file_as, "Ctrl+Shift+S")
        file_menu.addSeparator()
        self._add_action(file_menu, "导出 HTML…", self.export_html, "Ctrl+E")
        file_menu.addSeparator()
        self._add_action(file_menu, "退出(&Q)", self.close, "Alt+F4")

        # 编辑菜单
        edit_menu = mb.addMenu("编辑(&E)")
        self._add_action(edit_menu, "撤销", self.editor.undo, "Ctrl+Z")
        self._add_action(edit_menu, "重做", self.editor.redo, "Ctrl+Y")
        edit_menu.addSeparator()
        self._add_action(edit_menu, "剪切", self.editor.cut, "Ctrl+X")
        self._add_action(edit_menu, "复制", self.editor.copy, "Ctrl+C")
        self._add_action(edit_menu, "粘贴", self.editor.paste, "Ctrl+V")
        edit_menu.addSeparator()
        self._add_action(edit_menu, "全选", self.editor.selectAll, "Ctrl+A")

        # 插入菜单
        insert_menu = mb.addMenu("插入(&I)")
        self._add_action(insert_menu, "标题 H1", lambda: self.editor.insert_snippet("# "))
        self._add_action(insert_menu, "标题 H2", lambda: self.editor.insert_snippet("## "))
        self._add_action(insert_menu, "标题 H3", lambda: self.editor.insert_snippet("### "))
        insert_menu.addSeparator()
        self._add_action(insert_menu, "加粗", lambda: self.editor.wrap_selection("**", "**"), "Ctrl+B")
        self._add_action(insert_menu, "斜体", lambda: self.editor.wrap_selection("*", "*"), "Ctrl+I")
        self._add_action(insert_menu, "行内代码", lambda: self.editor.wrap_selection("`", "`"))
        insert_menu.addSeparator()
        self._add_action(insert_menu, "代码块", lambda: self.editor.insert_code_block())
        self._add_action(insert_menu, "引用块", lambda: self.editor.insert_snippet("> "))
        self._add_action(insert_menu, "分割线", lambda: self.editor.insert_snippet("\n---\n"))
        self._add_action(insert_menu, "表格模板", lambda: self.editor.insert_table())

        # 视图菜单
        view_menu = mb.addMenu("视图(&V)")
        self._add_action(view_menu, "仅显示编辑器", self.show_editor_only, "Ctrl+1")
        self._add_action(view_menu, "并排显示", self.show_split, "Ctrl+2")
        self._add_action(view_menu, "仅显示预览", self.show_preview_only, "Ctrl+3")
        view_menu.addSeparator()
        self._add_action(view_menu, "增大字体", self.editor.zoom_in, "Ctrl+=")
        self._add_action(view_menu, "减小字体", self.editor.zoom_out, "Ctrl+-")

        # 帮助菜单
        help_menu = mb.addMenu("帮助(&H)")
        self._add_action(help_menu, "Markdown 语法参考", self.show_help)
        self._add_action(help_menu, "关于", self.show_about)

    def _add_action(self, menu, text, slot, shortcut=None):
        action = QAction(text, self)
        if shortcut:
            action.setShortcut(QKeySequence(shortcut))
        action.triggered.connect(slot)
        menu.addAction(action)
        return action

    def _init_toolbar(self):
        tb = QToolBar("工具栏")
        tb.setIconSize(QSize(18, 18))
        tb.setMovable(False)
        tb.setStyleSheet("QToolBar { spacing: 4px; padding: 3px 8px; }")
        self.addToolBar(tb)

        def btn(label, slot, tip=""):
            a = QAction(label, self)
            a.setToolTip(tip)
            a.triggered.connect(slot)
            tb.addAction(a)
            return a

        btn("新建", self.new_file, "新建文件 Ctrl+N")
        btn("打开", self.open_file_dialog, "打开文件 Ctrl+O")
        btn("保存", self.save_file, "保存文件 Ctrl+S")
        tb.addSeparator()
        btn("B", lambda: self.editor.wrap_selection("**", "**"), "加粗 Ctrl+B")
        btn("I", lambda: self.editor.wrap_selection("*", "*"), "斜体 Ctrl+I")
        btn("`", lambda: self.editor.wrap_selection("`", "`"), "行内代码")
        tb.addSeparator()
        btn("H1", lambda: self.editor.insert_snippet("# "), "插入一级标题")
        btn("H2", lambda: self.editor.insert_snippet("## "), "插入二级标题")
        btn("H3", lambda: self.editor.insert_snippet("### "), "插入三级标题")
        tb.addSeparator()
        btn("导出HTML", self.export_html, "导出为 HTML 文件")

    def _init_statusbar(self):
        sb = self.statusBar()
        self.lbl_file = QLabel("未命名")
        self.lbl_pos = QLabel("第 1 行，第 1 列")
        self.lbl_count = QLabel("0 字符")
        sb.addWidget(self.lbl_file, 1)
        sb.addPermanentWidget(self.lbl_count)
        sb.addPermanentWidget(self.lbl_pos)

    def _connect_signals(self):
        self.editor.textChanged.connect(self._on_text_changed)
        self.editor.cursorPositionChanged.connect(self._update_cursor_pos)

        # 延迟渲染，避免每次击键都触发
        self._render_timer = QTimer()
        self._render_timer.setSingleShot(True)
        self._render_timer.timeout.connect(self._render_preview)

    # ──────────────── 主题 ────────────────

    def _apply_theme(self):
        self.setStyleSheet("""
            QMainWindow { background: #fafafa; }
            QMenuBar {
                background: #f3f3f3;
                color: #333333;
                border-bottom: 1px solid #e0e0e0;
                font-size: 13px;
            }
            QMenuBar::item:selected { background: #e0e0e0; }
            QMenu {
                background: #ffffff;
                color: #333333;
                border: 1px solid #d0d0d0;
                font-size: 13px;
            }
            QMenu::item:selected { background: #e8e8e8; }
            QMenu::separator { background: #e0e0e0; }
            QToolBar {
                background: #f3f3f3;
                border-bottom: 1px solid #e0e0e0;
                color: #333333;
                font-size: 13px;
            }
            QToolBar QToolButton {
                color: #444444;
                padding: 3px 10px;
                border-radius: 3px;
                font-size: 13px;
            }
            QToolBar QToolButton:hover { background: #e0e0e0; }
            QStatusBar {
                background: #f3f3f3;
                color: #888888;
                border-top: 1px solid #e0e0e0;
                font-size: 12px;
            }
            QSplitter::handle { background: #d0d0d0; }
        """)

    # ──────────────── 事件处理 ────────────────

    def _on_text_changed(self):
        self.is_modified = True
        self._update_title()
        self._update_count()
        self._render_timer.start(300)  # 300ms 防抖

    def _render_preview(self):
        self.preview.render(self.editor.toPlainText())

    def _update_title(self):
        name = os.path.basename(self.current_file) if self.current_file else "未命名"
        mark = " •" if self.is_modified else ""
        self.setWindowTitle(f"{name}{mark} — Markdown 编辑器")
        self.lbl_file.setText(name)

    def _update_cursor_pos(self):
        cursor = self.editor.textCursor()
        line = cursor.blockNumber() + 1
        col = cursor.columnNumber() + 1
        self.lbl_pos.setText(f"第 {line} 行，第 {col} 列")

    def _update_count(self):
        text = self.editor.toPlainText()
        self.lbl_count.setText(f"{len(text)} 字符")

    def _autosave(self):
        if self.current_file and self.is_modified:
            self._do_save(self.current_file)

    # ──────────────── 文件操作 ────────────────

    def new_file(self):
        if not self._check_unsaved():
            return
        self.editor.clear()
        self.current_file = None
        self.is_modified = False
        self._update_title()

    def open_file_dialog(self, path=None):
        if not self._check_unsaved():
            return
        if not path:
            path, _ = QFileDialog.getOpenFileName(
                self, "打开文件", "",
                "Markdown 文件 (*.md *.markdown);;文本文件 (*.txt);;所有文件 (*)"
            )
        if path:
            self.open_file(path)

    def open_file(self, path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            self.editor.setPlainText(content)
            self.current_file = path
            self.is_modified = False
            self._update_title()
            self._render_preview()
        except Exception as e:
            QMessageBox.critical(self, "错误", f"无法打开文件：\n{e}")

    def save_file(self):
        if self.current_file:
            self._do_save(self.current_file)
        else:
            self.save_file_as()

    def save_file_as(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "另存为", "",
            "Markdown 文件 (*.md);;文本文件 (*.txt);;所有文件 (*)"
        )
        if path:
            self._do_save(path)
            self.current_file = path
            self._update_title()

    def _do_save(self, path):
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self.editor.toPlainText())
            self.is_modified = False
            self._update_title()
            self.statusBar().showMessage("已保存", 2000)
        except Exception as e:
            QMessageBox.critical(self, "保存失败", f"无法保存文件：\n{e}")

    def export_html(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "导出 HTML", "",
            "HTML 文件 (*.html);;所有文件 (*)"
        )
        if path:
            try:
                html = self.preview.get_full_html()
                with open(path, "w", encoding="utf-8") as f:
                    f.write(html)
                self.statusBar().showMessage(f"已导出到 {path}", 3000)
            except Exception as e:
                QMessageBox.critical(self, "导出失败", str(e))

    def _check_unsaved(self):
        if not self.is_modified:
            return True
        reply = QMessageBox.question(
            self, "未保存的更改",
            "当前文档有未保存的更改，是否保存？",
            QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel
        )
        if reply == QMessageBox.Save:
            self.save_file()
            return True
        elif reply == QMessageBox.Discard:
            return True
        return False

    # ──────────────── 视图切换 ────────────────

    def show_editor_only(self):
        self.splitter.setSizes([1, 0])

    def show_split(self):
        w = self.splitter.width()
        self.splitter.setSizes([w // 2, w // 2])

    def show_preview_only(self):
        self.splitter.setSizes([0, 1])

    # ──────────────── 帮助 ────────────────

    def show_help(self):
        help_md = """# Markdown 语法快速参考

## 标题
```
# 一级标题
## 二级标题
### 三级标题
```

## 文字格式
```
**加粗**   *斜体*   ~~删除线~~   `行内代码`
```

## 列表
```
- 无序项目
1. 有序项目
```

## 链接与图片
```
[链接文字](https://example.com)
![图片描述](image.png)
```

## 代码块
````
```python
print("Hello World")
```
````

## 引用
```
> 引用内容
```

## 表格
```
| 列1 | 列2 |
|-----|-----|
| 内容 | 内容 |
```
"""
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QTextBrowser
        dlg = QDialog(self)
        dlg.setWindowTitle("Markdown 语法参考")
        dlg.resize(600, 500)
        layout = QVBoxLayout(dlg)
        browser = QTextBrowser()
        import markdown
        browser.setHtml(markdown.markdown(help_md, extensions=["fenced_code", "tables"]))
        layout.addWidget(browser)
        dlg.exec_()

    def show_about(self):
        QMessageBox.about(
            self, "关于",
            "<h3>Markdown 桌面编辑器</h3>"
            "<p>基于 Python + PyQt5 开发</p>"
            "<p>支持实时预览、语法高亮、导出 HTML 等功能</p>"
        )

    # ──────────────── 关闭事件 ────────────────

    def closeEvent(self, event):
        if self._check_unsaved():
            event.accept()
        else:
            event.ignore()

"""
Markdown 编辑器组件 - 带语法高亮
"""

from PyQt5.QtWidgets import QPlainTextEdit, QTextEdit, QWidget
from PyQt5.QtCore import Qt, QRect, QSize
from PyQt5.QtGui import (
    QFont, QColor, QPainter, QTextFormat,
    QSyntaxHighlighter, QTextCharFormat, QFontMetrics
)
import re


# ──────────────── 语法高亮器 ────────────────

class MarkdownHighlighter(QSyntaxHighlighter):
    def __init__(self, document):
        super().__init__(document)
        self.rules = []

        def fmt(color, bold=False, italic=False):
            f = QTextCharFormat()
            f.setForeground(QColor(color))
            if bold:
                f.setFontWeight(700)
            if italic:
                f.setFontItalic(True)
            return f

        def mono_fmt(color):
            f = QTextCharFormat()
            f.setForeground(QColor(color))
            f.setFontFamilies(["Consolas", "Courier New", "JetBrains Mono"])
            return f

        # VSCode light theme 配色
        # 标题 H1-H6 — 深蓝紫色
        self.rules += [(re.compile(r"^#{1,6}\s.*$"), fmt("#000080", bold=True))]
        # 加粗 (**text**) — 前置反斜杠的 * 不算转义
        self.rules += [(re.compile(r"(?<!\\)\*\*(.+?)(?<!\\)\*\*"), fmt("#000000", bold=True))]
        self.rules += [(re.compile(r"(?<!\\)__(.+?)(?<!\\)__"), fmt("#000000", bold=True))]
        # 斜体 (*text*, _text_) — 使用负向后顾忽略前置反斜杠
        self.rules += [(re.compile(r"(?<!\\)\*([^*]+?)(?<!\\)\*"), fmt("#333333", italic=True))]
        self.rules += [(re.compile(r"(?<!\\)_([^_]+?)(?<!\\)_"), fmt("#333333", italic=True))]
        # 删除线
        self.rules += [(re.compile(r"~~(.+?)~~"), fmt("#999999"))]
        # 行内代码 — 忽略被转义的反引号
        self.rules += [(re.compile(r"(?<!\\)`[^`]+(?<!\\)`"), mono_fmt("#a31515"))]
        # 链接文字
        self.rules += [(re.compile(r"\[([^\]]+)\]\([^\)]+\)"), fmt("#0066cc"))]
        self.rules += [(re.compile(r"https?://\S+"), fmt("#0066cc"))]
        # 图片
        self.rules += [(re.compile(r"!\[([^\]]*)\]\([^\)]+\)"), fmt("#0066cc"))]
        # 引用
        self.rules += [(re.compile(r"^>.*$"), fmt("#666666", italic=True))]
        # 分割线
        self.rules += [(re.compile(r"^(-{3,}|\*{3,}|_{3,})$"), fmt("#bbbbbb"))]
        # 无序列表标记 — 匹配 - + * 号标记符（不匹配 * 斜体内容）
        self.rules += [(re.compile(r"^(\s*)([-*+])(?=\s)"), fmt("#0000ff"))]
        # 有序列表
        self.rules += [(re.compile(r"^\s*\d+\.(?=\s)"), fmt("#0000ff"))]
        # 代码块标记
        self.rules += [(re.compile(r"^```.*$"), mono_fmt("#a31515"))]
        # 表格分隔行
        self.rules += [(re.compile(r"^\|[-| :]+\|$"), fmt("#999999"))]
        # 表格竖线（仅匹配表格行中的 |）
        self.rules += [(re.compile(r"\|"), fmt("#999999"))]

        self._in_code_block = False
        self._code_fmt = mono_fmt("#333333")
        self._code_fmt.setBackground(QColor("#f5f5f5"))

    def highlightBlock(self, text):
        # 代码块状态机
        if text.startswith("```"):
            self._in_code_block = not self._in_code_block
            self.setFormat(0, len(text), self._code_fmt)
            self.setCurrentBlockState(1 if self._in_code_block else 0)
            return

        if self.previousBlockState() == 1:
            self.setFormat(0, len(text), self._code_fmt)
            self.setCurrentBlockState(1)
            return

        self.setCurrentBlockState(0)

        for pattern, fmt in self.rules:
            for m in pattern.finditer(text):
                self.setFormat(m.start(), m.end() - m.start(), fmt)


# ──────────────── 行号区域 ────────────────

class LineNumberArea(QWidget):
    def __init__(self, editor):
        super().__init__(editor)
        self.editor = editor

    def sizeHint(self):
        return QSize(self.editor.line_number_area_width(), 0)

    def paintEvent(self, event):
        self.editor.line_number_area_paint_event(event)


# ──────────────── 编辑器主体 ────────────────

class MarkdownEditor(QPlainTextEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_font()
        self._setup_style()

        self.line_number_area = LineNumberArea(self)
        self.highlighter = MarkdownHighlighter(self.document())

        self.blockCountChanged.connect(self._update_line_number_area_width)
        self.updateRequest.connect(self._update_line_number_area)
        self.cursorPositionChanged.connect(self._highlight_current_line)

        self._update_line_number_area_width(0)
        self._highlight_current_line()

        self.setPlaceholderText("在这里输入 Markdown 内容…\n\n# 标题\n**加粗** *斜体* `代码`")

    def _setup_font(self):
        font = QFont()
        font.setFamilies(["Consolas", "Courier New", "JetBrains Mono", "monospace"])
        font.setPointSize(12)
        self.setFont(font)
        self.setTabStopDistance(QFontMetrics(font).horizontalAdvance(" ") * 4)

    def _setup_style(self):
        self.setStyleSheet("""
            QPlainTextEdit {
                background-color: #ffffff;
                color: #333333;
                border: none;
                selection-background-color: #cce0ff;
                padding: 8px 8px 8px 4px;
            }
            QScrollBar:vertical {
                background: #f5f5f5;
                width: 10px;
                border-left: 1px solid #e0e0e0;
            }
            QScrollBar::handle:vertical {
                background: #c0c0c0;
                border-radius: 5px;
                min-height: 20px;
                margin: 2px;
            }
            QScrollBar::handle:vertical:hover { background: #a0a0a0; }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
        """)

    # ──────────────── 行号 ────────────────

    def line_number_area_width(self):
        digits = len(str(max(1, self.blockCount())))
        return 12 + self.fontMetrics().horizontalAdvance("9") * max(digits, 3)

    def _update_line_number_area_width(self, _=0):
        self.setViewportMargins(self.line_number_area_width(), 0, 0, 0)

    def _update_line_number_area(self, rect, dy):
        if dy:
            self.line_number_area.scroll(0, dy)
        else:
            self.line_number_area.update(0, rect.y(), self.line_number_area.width(), rect.height())
        if rect.contains(self.viewport().rect()):
            self._update_line_number_area_width()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        cr = self.contentsRect()
        self.line_number_area.setGeometry(QRect(cr.left(), cr.top(), self.line_number_area_width(), cr.height()))

    def line_number_area_paint_event(self, event):
        painter = QPainter(self.line_number_area)
        painter.fillRect(event.rect(), QColor("#f5f5f5"))

        block = self.firstVisibleBlock()
        block_number = block.blockNumber()
        top = round(self.blockBoundingGeometry(block).translated(self.contentOffset()).top())
        bottom = top + round(self.blockBoundingRect(block).height())
        cur_line = self.textCursor().blockNumber()

        font = self.font()
        font.setPointSize(10)
        painter.setFont(font)

        while block.isValid() and top <= event.rect().bottom():
            if block.isVisible() and bottom >= event.rect().top():
                color = QColor("#000080") if block_number == cur_line else QColor("#999999")
                painter.setPen(color)
                painter.drawText(
                    0, top,
                    self.line_number_area.width() - 6,
                    self.fontMetrics().height(),
                    Qt.AlignRight, str(block_number + 1)
                )
            block = block.next()
            top = bottom
            bottom = top + round(self.blockBoundingRect(block).height())
            block_number += 1

    def _highlight_current_line(self):
        selections = []
        if not self.isReadOnly():
            sel = QTextEdit.ExtraSelection()
            sel.format.setBackground(QColor("#f0f4ff"))
            sel.format.setProperty(QTextFormat.FullWidthSelection, True)
            sel.cursor = self.textCursor()
            sel.cursor.clearSelection()
            selections.append(sel)
        self.setExtraSelections(selections)

    # ──────────────── 快捷插入 ────────────────

    def insert_snippet(self, text):
        cursor = self.textCursor()
        cursor.movePosition(cursor.StartOfLine)
        cursor.insertText(text)
        self.setFocus()

    def wrap_selection(self, before, after):
        cursor = self.textCursor()
        selected = cursor.selectedText()
        if selected:
            cursor.insertText(f"{before}{selected}{after}")
        else:
            pos = cursor.position()
            placeholder = "文字"
            cursor.insertText(f"{before}{placeholder}{after}")
            cursor.setPosition(pos + len(before))
            cursor.movePosition(cursor.Right, cursor.KeepAnchor, len(placeholder))
            self.setTextCursor(cursor)
        self.setFocus()

    def insert_code_block(self):
        cursor = self.textCursor()
        cursor.insertText("\n```python\n\n```\n")
        # 将光标移到代码块内
        cursor.movePosition(cursor.Up)
        cursor.movePosition(cursor.Up)
        self.setTextCursor(cursor)
        self.setFocus()

    def insert_table(self):
        table = "\n| 列1 | 列2 | 列3 |\n|-----|-----|-----|\n| 内容 | 内容 | 内容 |\n"
        self.textCursor().insertText(table)
        self.setFocus()

    def zoom_in(self):
        font = self.font()
        font.setPointSize(min(font.pointSize() + 1, 24))
        self.setFont(font)

    def zoom_out(self):
        font = self.font()
        font.setPointSize(max(font.pointSize() - 1, 8))
        self.setFont(font)

    # ──────────────── Tab 键缩进 ────────────────

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Tab:
            cursor = self.textCursor()
            if cursor.hasSelection():
                # 多行缩进
                start = cursor.selectionStart()
                end = cursor.selectionEnd()
                cursor.setPosition(start)
                cursor.movePosition(cursor.StartOfLine)
                cursor.setPosition(end, cursor.KeepAnchor)
                selected = cursor.selectedText()
                indented = selected.replace("\u2029", "\n    ").replace("\n", "\n    ")
                cursor.insertText("    " + indented)
            else:
                cursor.insertText("    ")
            return
        if event.key() == Qt.Key_Return:
            # 自动续写列表
            cursor = self.textCursor()
            line = cursor.block().text()
            m = re.match(r"^(\s*)([-*+]|\d+\.)\s", line)
            if m:
                prefix = m.group(1)
                marker = m.group(2)
                if re.match(r"\d+", marker):
                    n = int(marker.rstrip(".")) + 1
                    next_marker = f"{n}."
                else:
                    next_marker = marker
                super().keyPressEvent(event)
                self.textCursor().insertText(f"{prefix}{next_marker} ")
                return
        super().keyPressEvent(event)

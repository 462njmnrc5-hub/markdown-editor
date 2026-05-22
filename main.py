"""
Markdown 桌面编辑器 - 主程序
依赖: PyQt5, markdown, Pygments
"""

import sys
import os
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt
from editor_window import EditorWindow


def main():
    QApplication.setAttribute(Qt.AA_ShareOpenGLContexts, True)
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    app = QApplication(sys.argv)
    app.setApplicationName("Markdown 编辑器")
    app.setOrganizationName("MarkdownApp")

    window = EditorWindow()
    window.show()

    if len(sys.argv) > 1 and os.path.isfile(sys.argv[1]):
        window.open_file(sys.argv[1])

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()

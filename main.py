"""
宠物信息管理系统 - 主入口
Pet Information Management System (PIMS)
"""

import os
import sys

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 设置环境变量以修复高DPI下的字体渲染问题
os.environ["QT_FONT_DPI"] = "96"

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import QApplication

from src.views.login_window import LoginWindow
from src.views.main_window import MainWindow


def main():
    """主函数"""
    # 启用高DPI支持 (PyQt5.6+)
    if hasattr(Qt.ApplicationAttribute, "AA_EnableHighDpiScaling"):
        QApplication.setAttribute(Qt.ApplicationAttribute.AA_EnableHighDpiScaling, True)
    if hasattr(Qt.ApplicationAttribute, "AA_UseHighDpiPixmaps"):
        QApplication.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps, True)

    app = QApplication(sys.argv)

    # 设置应用信息
    app.setApplicationName("宠物信息管理系统")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("PIMS")

    # 设置默认字体 - 使用微软雅黑
    font = QFont("Microsoft YaHei", 10)
    font.setStyleHint(QFont.StyleHint.SansSerif)
    app.setFont(font)

    # 显示登录窗口
    login_window = LoginWindow()

    def on_login_success(user):
        """登录成功回调"""
        main_window = MainWindow(user)
        main_window.show()

    login_window.login_success.connect(on_login_success)
    login_window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()

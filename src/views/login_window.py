"""
登录窗口
"""

from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QSpacerItem,
    QVBoxLayout,
    QWidget,
)

from ..models.user import User
from ..utils.styles import LOGIN_STYLE


class LoginWindow(QWidget):
    """登录窗口"""

    login_success = pyqtSignal(object)  # 登录成功信号，传递用户对象

    def __init__(self):
        super().__init__()
        self.setWindowTitle("宠物信息管理系统 - 登录")
        self.setFixedSize(450, 550)
        self.setObjectName("loginWidget")
        self.setStyleSheet(LOGIN_STYLE)
        self._init_ui()

    def _init_ui(self):
        """初始化界面"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(40, 40, 40, 40)

        # 添加顶部间距
        main_layout.addSpacerItem(
            QSpacerItem(
                20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding
            )
        )

        # 登录框架
        login_frame = QFrame()
        login_frame.setObjectName("loginFrame")
        frame_layout = QVBoxLayout(login_frame)
        frame_layout.setContentsMargins(30, 40, 30, 40)
        frame_layout.setSpacing(20)

        # 标题
        title_label = QLabel("宠物信息管理系统")
        title_label.setObjectName("titleLabel")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        frame_layout.addWidget(title_label)

        # 副标题
        subtitle_label = QLabel("Pet Information Management System")
        subtitle_label.setObjectName("subtitleLabel")
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        frame_layout.addWidget(subtitle_label)

        frame_layout.addSpacing(20)

        # 用户名输入
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("请输入用户名")
        self.username_input.setMinimumHeight(45)
        frame_layout.addWidget(self.username_input)

        # 密码输入
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("请输入密码")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setMinimumHeight(45)
        self.password_input.returnPressed.connect(self._on_login)
        frame_layout.addWidget(self.password_input)

        frame_layout.addSpacing(10)

        # 登录按钮
        login_btn = QPushButton("登 录")
        login_btn.setObjectName("loginBtn")
        login_btn.setMinimumHeight(45)
        login_btn.clicked.connect(self._on_login)
        frame_layout.addWidget(login_btn)

        # 注册按钮
        register_btn = QPushButton("注册新账户")
        register_btn.setObjectName("registerBtn")
        register_btn.setMinimumHeight(40)
        register_btn.clicked.connect(self._on_register)
        frame_layout.addWidget(register_btn)

        main_layout.addWidget(login_frame)

        # 添加底部间距
        main_layout.addSpacerItem(
            QSpacerItem(
                20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding
            )
        )

        # 版权信息
        copyright_label = QLabel("© 2025 PIMS - 宠物信息管理系统")
        copyright_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        copyright_label.setStyleSheet("color: #999; font-size: 12px;")
        main_layout.addWidget(copyright_label)

    def _on_login(self):
        """登录事件"""
        username = self.username_input.text().strip()
        password = self.password_input.text()

        if not username:
            QMessageBox.warning(self, "提示", "请输入用户名")
            self.username_input.setFocus()
            return

        if not password:
            QMessageBox.warning(self, "提示", "请输入密码")
            self.password_input.setFocus()
            return

        # 验证用户
        user = User.authenticate(username, password)
        if user:
            self.login_success.emit(user)
            self.close()
        else:
            QMessageBox.warning(self, "登录失败", "用户名或密码错误")
            self.password_input.clear()
            self.password_input.setFocus()

    def _on_register(self):
        """注册事件"""
        self._show_register_dialog()

    def _show_register_dialog(self):
        """显示注册对话框"""
        from PyQt5.QtWidgets import QDialog, QFormLayout

        dialog = QDialog(self)
        dialog.setWindowTitle("注册新账户")
        dialog.setFixedSize(350, 250)
        dialog.setStyleSheet("""
            QDialog {
                background-color: white;
            }
            QLineEdit {
                padding: 10px;
                border: 1px solid #ddd;
                border-radius: 4px;
            }
            QLineEdit:focus {
                border-color: #4CAF50;
            }
            QPushButton {
                padding: 10px 20px;
                border-radius: 4px;
            }
        """)

        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(15)

        # 标题
        title = QLabel("创建新账户")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #4CAF50;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # 表单
        form_layout = QFormLayout()
        form_layout.setSpacing(10)

        reg_username = QLineEdit()
        reg_username.setPlaceholderText("用户名")
        form_layout.addRow("用户名:", reg_username)

        reg_password = QLineEdit()
        reg_password.setPlaceholderText("密码")
        reg_password.setEchoMode(QLineEdit.EchoMode.Password)
        form_layout.addRow("密码:", reg_password)

        reg_confirm = QLineEdit()
        reg_confirm.setPlaceholderText("确认密码")
        reg_confirm.setEchoMode(QLineEdit.EchoMode.Password)
        form_layout.addRow("确认密码:", reg_confirm)

        layout.addLayout(form_layout)

        # 按钮
        btn_layout = QHBoxLayout()

        cancel_btn = QPushButton("取消")
        cancel_btn.setStyleSheet(
            "background-color: #f5f5f5; color: #333; border: 1px solid #ddd;"
        )
        cancel_btn.clicked.connect(dialog.reject)
        btn_layout.addWidget(cancel_btn)

        confirm_btn = QPushButton("注册")
        confirm_btn.setStyleSheet(
            "background-color: #4CAF50; color: white; border: none;"
        )

        def do_register():
            username = reg_username.text().strip()
            password = reg_password.text()
            confirm = reg_confirm.text()

            if not username:
                QMessageBox.warning(dialog, "提示", "请输入用户名")
                return

            if len(username) < 3:
                QMessageBox.warning(dialog, "提示", "用户名至少3个字符")
                return

            if not password:
                QMessageBox.warning(dialog, "提示", "请输入密码")
                return

            if len(password) < 6:
                QMessageBox.warning(dialog, "提示", "密码至少6个字符")
                return

            if password != confirm:
                QMessageBox.warning(dialog, "提示", "两次输入的密码不一致")
                return

            # 检查用户名是否已存在
            if User.get_by_username(username):
                QMessageBox.warning(dialog, "提示", "用户名已存在")
                return

            # 创建用户
            user = User.create(username, password)
            if user:
                QMessageBox.information(dialog, "成功", "注册成功，请登录")
                dialog.accept()
                self.username_input.setText(username)
                self.password_input.setFocus()
            else:
                QMessageBox.warning(dialog, "错误", "注册失败，请重试")

        confirm_btn.clicked.connect(do_register)
        btn_layout.addWidget(confirm_btn)

        layout.addLayout(btn_layout)

        dialog.exec_()

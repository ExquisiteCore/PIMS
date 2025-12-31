"""
主窗口
"""

from typing import Optional

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QSpacerItem,
    QStackedWidget,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)

from ..models.pet import Pet
from ..models.user import User
from ..models.vaccine_record import VaccineRecord
from ..utils.styles import MAIN_STYLE


class MainWindow(QMainWindow):
    """主窗口"""

    def __init__(self, user: User):
        super().__init__()
        self.user = user
        self.current_pet: Optional[Pet] = None

        self.setWindowTitle(f"宠物信息管理系统 - {user.username}")
        self.setMinimumSize(1200, 800)
        self.setStyleSheet(MAIN_STYLE)

        self._init_ui()
        self._check_reminders()

    def _init_ui(self):
        """初始化界面"""
        # 中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # 主布局
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # 左侧导航栏
        nav_frame = self._create_nav_panel()
        main_layout.addWidget(nav_frame)

        # 右侧内容区
        content_frame = QFrame()
        content_frame.setStyleSheet("background-color: #f5f5f5;")
        content_layout = QVBoxLayout(content_frame)
        content_layout.setContentsMargins(20, 20, 20, 20)

        # 内容堆叠窗口 - 必须在 header 之前创建，因为 header 中的信号会用到它
        self.content_stack = QStackedWidget()

        # 顶部标题栏
        header = self._create_header()
        content_layout.addWidget(header)

        content_layout.addWidget(self.content_stack)

        # 初始化各页面
        self._init_pages()

        main_layout.addWidget(content_frame, 1)

        # 创建状态栏
        status_bar: Optional[QStatusBar] = self.statusBar()
        if status_bar is not None:
            status_bar.showMessage("就绪")

    def _create_nav_panel(self) -> QFrame:
        """创建左侧导航面板"""
        nav_frame = QFrame()
        nav_frame.setFixedWidth(220)
        nav_frame.setStyleSheet("""
            QFrame {
                background-color: #2c3e50;
            }
            QLabel {
                color: white;
            }
            QPushButton {
                background-color: transparent;
                color: white;
                text-align: left;
                padding-left: 20px;
                padding-right: 20px;
                border: none;
                border-radius: 0;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #34495e;
            }
            QPushButton:checked {
                background-color: #4CAF50;
            }
        """)

        layout = QVBoxLayout(nav_frame)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Logo区域
        logo_frame = QFrame()
        logo_frame.setStyleSheet("background-color: #1a252f; padding: 20px;")
        logo_layout = QVBoxLayout(logo_frame)

        logo_label = QLabel("PIMS")
        logo_label.setStyleSheet("font-size: 28px; font-weight: bold; color: #4CAF50;")
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_layout.addWidget(logo_label)

        subtitle = QLabel("宠物信息管理系统")
        subtitle.setStyleSheet("font-size: 12px; color: #bdc3c7;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_layout.addWidget(subtitle)

        layout.addWidget(logo_frame)

        # 导航按钮
        self.nav_buttons: list[QPushButton] = []
        nav_items = [
            ("首页概览", "home"),
            ("宠物管理", "pets"),
            ("医疗记录", "medical"),
            ("疫苗驱虫", "vaccine"),
            ("日常记录", "daily"),
            ("健康分析", "analysis"),
            ("数据导出", "export"),
        ]

        for text, name in nav_items:
            btn = QPushButton(f"  {text}")
            btn.setObjectName(name)
            btn.setCheckable(True)
            btn.setFixedHeight(45)
            btn.clicked.connect(lambda checked, n=name: self._on_nav_click(n))
            layout.addWidget(btn)
            self.nav_buttons.append(btn)

        # 设置首页为选中状态
        self.nav_buttons[0].setChecked(True)

        layout.addSpacerItem(
            QSpacerItem(
                20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding
            )
        )

        # 用户信息
        user_frame = QFrame()
        user_frame.setStyleSheet("background-color: #1a252f; padding: 15px;")
        user_layout = QVBoxLayout(user_frame)

        user_label = QLabel(f"当前用户: {self.user.username}")
        user_label.setStyleSheet("color: #bdc3c7; font-size: 12px;")
        user_layout.addWidget(user_label)

        logout_btn = QPushButton("退出登录")
        logout_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                padding: 10px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        logout_btn.clicked.connect(self._on_logout)
        user_layout.addWidget(logout_btn)

        layout.addWidget(user_frame)

        return nav_frame

    def _create_header(self) -> QFrame:
        """创建顶部标题栏"""
        header = QFrame()
        header.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
            }
        """)
        header.setFixedHeight(60)

        layout = QHBoxLayout(header)
        layout.setContentsMargins(15, 10, 15, 10)

        # 页面标题
        self.page_title = QLabel("首页概览")
        self.page_title.setStyleSheet(
            "font-size: 20px; font-weight: bold; color: #333;"
        )
        self.page_title.setMinimumHeight(36)
        layout.addWidget(self.page_title)

        layout.addStretch()

        # 宠物选择器
        self.pet_selector_label = QLabel("当前宠物: ")
        self.pet_selector_label.setStyleSheet("color: #666;")
        layout.addWidget(self.pet_selector_label)

        self.pet_selector = QComboBox()
        self.pet_selector.setMinimumWidth(150)
        self.pet_selector.currentIndexChanged.connect(self._on_pet_changed)
        layout.addWidget(self.pet_selector)

        self._refresh_pet_selector()

        return header

    def _init_pages(self):
        """初始化各个页面"""
        # 导入各页面
        from .analysis_page import AnalysisPage
        from .daily_page import DailyPage
        from .export_page import ExportPage
        from .home_page import HomePage
        from .medical_page import MedicalPage
        from .pet_page import PetPage
        from .vaccine_page import VaccinePage

        # 创建页面实例
        self.home_page = HomePage(self)
        self.pet_page = PetPage(self)
        self.medical_page = MedicalPage(self)
        self.vaccine_page = VaccinePage(self)
        self.daily_page = DailyPage(self)
        self.analysis_page = AnalysisPage(self)
        self.export_page = ExportPage(self)

        # 添加到堆叠窗口
        self.content_stack.addWidget(self.home_page)
        self.content_stack.addWidget(self.pet_page)
        self.content_stack.addWidget(self.medical_page)
        self.content_stack.addWidget(self.vaccine_page)
        self.content_stack.addWidget(self.daily_page)
        self.content_stack.addWidget(self.analysis_page)
        self.content_stack.addWidget(self.export_page)

        # 页面名称映射
        self.page_map: dict[str, tuple[int, str]] = {
            "home": (0, "首页概览"),
            "pets": (1, "宠物管理"),
            "medical": (2, "医疗记录"),
            "vaccine": (3, "疫苗驱虫"),
            "daily": (4, "日常记录"),
            "analysis": (5, "健康分析"),
            "export": (6, "数据导出"),
        }

    def _on_nav_click(self, name: str):
        """导航按钮点击事件"""
        # 更新按钮状态
        for btn in self.nav_buttons:
            btn.setChecked(btn.objectName() == name)

        # 切换页面
        if name in self.page_map:
            index, title = self.page_map[name]
            self.content_stack.setCurrentIndex(index)
            self.page_title.setText(title)

            # 刷新页面数据
            self._refresh_current_page()

    def _on_logout(self):
        """退出登录"""
        reply = QMessageBox.question(
            self,
            "确认退出",
            "确定要退出登录吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,  # type: ignore[arg-type]
            QMessageBox.StandardButton.No,
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.close()
            # 重新显示登录窗口
            from .login_window import LoginWindow

            self.login_window = LoginWindow()
            self.login_window.login_success.connect(self._on_relogin)
            self.login_window.show()

    def _on_relogin(self, user):
        """重新登录"""
        new_window = MainWindow(user)
        new_window.show()

    def _refresh_pet_selector(self):
        """刷新宠物选择器"""
        self.pet_selector.clear()
        pets = Pet.get_by_user(self.user.id)

        if pets:
            for pet in pets:
                self.pet_selector.addItem(f"{pet.name} ({pet.species})", pet.id)
            self.current_pet = pets[0]
        else:
            self.pet_selector.addItem("暂无宠物", None)
            self.current_pet = None

    def _on_pet_changed(self, index: int):
        """宠物选择变更"""
        pet_id = self.pet_selector.currentData()
        if pet_id:
            self.current_pet = Pet.get_by_id(pet_id)
        else:
            self.current_pet = None

        # 刷新当前页面
        self._refresh_current_page()

    def _refresh_current_page(self):
        """刷新当前页面"""
        current_widget = self.content_stack.currentWidget()
        if current_widget is not None and hasattr(current_widget, "refresh"):
            current_widget.refresh()  # type: ignore[union-attr]

    def _check_reminders(self):
        """检查提醒"""
        # 获取即将到期和已过期的提醒
        upcoming = VaccineRecord.get_upcoming_reminders(self.user.id, days=7)
        overdue = VaccineRecord.get_overdue_reminders(self.user.id)

        if overdue or upcoming:
            msg_parts: list[str] = []

            if overdue:
                msg_parts.append(f"有 {len(overdue)} 项疫苗/驱虫已过期！")

            if upcoming:
                msg_parts.append(f"有 {len(upcoming)} 项疫苗/驱虫将在7天内到期")

            QMessageBox.information(
                self,
                "提醒",
                "\n".join(msg_parts) + '\n\n请前往"疫苗驱虫"页面查看详情。',
            )

    def refresh_all(self):
        """刷新所有数据"""
        self._refresh_pet_selector()
        self._refresh_current_page()

"""
首页概览
"""

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from ..models.daily_record import DailyRecord
from ..models.medical_record import MedicalRecord
from ..models.pet import Pet
from ..models.vaccine_record import VaccineRecord


class HomePage(QWidget):
    """首页概览"""

    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self._init_ui()

    def _init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        layout.setSpacing(20)

        # 滚动区域
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet(
            "QScrollArea { border: none; background-color: transparent; }"
        )

        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setSpacing(20)

        # 欢迎信息
        welcome = QLabel(f"欢迎回来，{self.main_window.user.username}！")
        welcome.setStyleSheet("font-size: 24px; font-weight: bold; color: #333;")
        scroll_layout.addWidget(welcome)

        # 统计卡片区域
        self.stats_layout = QGridLayout()
        self.stats_layout.setSpacing(20)
        scroll_layout.addLayout(self.stats_layout)

        # 提醒区域
        reminder_label = QLabel("待办提醒")
        reminder_label.setStyleSheet(
            "font-size: 18px; font-weight: bold; color: #333; margin-top: 20px;"
        )
        scroll_layout.addWidget(reminder_label)

        self.reminder_frame = QFrame()
        self.reminder_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
                padding: 15px;
            }
        """)
        self.reminder_layout = QVBoxLayout(self.reminder_frame)
        scroll_layout.addWidget(self.reminder_frame)

        # 最近记录区域
        recent_label = QLabel("最近记录")
        recent_label.setStyleSheet(
            "font-size: 18px; font-weight: bold; color: #333; margin-top: 20px;"
        )
        scroll_layout.addWidget(recent_label)

        self.recent_frame = QFrame()
        self.recent_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
                padding: 15px;
            }
        """)
        self.recent_layout = QVBoxLayout(self.recent_frame)
        scroll_layout.addWidget(self.recent_frame)

        scroll_layout.addStretch()

        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)

        self.refresh()

    def _create_stat_card(
        self, title: str, value: str, color: str, description: str = ""
    ) -> QFrame:
        """创建统计卡片"""
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border-radius: 8px;
                border-left: 4px solid {color};
            }}
        """)
        card.setMinimumHeight(130)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(8)

        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 14px; color: #666;")
        title_label.setMinimumHeight(20)
        layout.addWidget(title_label)

        value_label = QLabel(value)
        value_label.setStyleSheet(
            f"font-size: 36px; font-weight: bold; color: {color};"
        )
        value_label.setMinimumHeight(45)
        layout.addWidget(value_label)

        if description:
            desc_label = QLabel(description)
            desc_label.setStyleSheet("font-size: 12px; color: #999;")
            desc_label.setMinimumHeight(18)
            layout.addWidget(desc_label)

        return card

    def refresh(self):
        """刷新数据"""
        user_id = self.main_window.user.id

        # 清除旧的统计卡片
        while self.stats_layout.count():
            item = self.stats_layout.takeAt(0)
            widget = item.widget() if item else None
            if widget:
                widget.deleteLater()

        # 获取统计数据
        pets = Pet.get_by_user(user_id)
        pet_count = len(pets)

        # 统计记录数量
        medical_count = 0
        vaccine_count = 0
        daily_count = 0

        for pet in pets:
            if pet.id is None:
                continue
            medical_count += len(MedicalRecord.get_by_pet(pet.id))
            vaccine_count += len(VaccineRecord.get_by_pet(pet.id))
            daily_count += len(DailyRecord.get_by_pet(pet.id, limit=30))

        # 获取提醒数量
        upcoming = VaccineRecord.get_upcoming_reminders(user_id, days=7)
        overdue = VaccineRecord.get_overdue_reminders(user_id)

        # 创建统计卡片
        self.stats_layout.addWidget(
            self._create_stat_card(
                "宠物数量", str(pet_count), "#4CAF50", "已登记的宠物"
            ),
            0,
            0,
        )
        self.stats_layout.addWidget(
            self._create_stat_card(
                "医疗记录", str(medical_count), "#2196F3", "所有就诊记录"
            ),
            0,
            1,
        )
        self.stats_layout.addWidget(
            self._create_stat_card(
                "疫苗驱虫", str(vaccine_count), "#9C27B0", "接种和驱虫记录"
            ),
            0,
            2,
        )
        self.stats_layout.addWidget(
            self._create_stat_card(
                "日常记录", str(daily_count), "#FF9800", "近30天记录"
            ),
            0,
            3,
        )

        # 更新提醒区域
        while self.reminder_layout.count():
            item = self.reminder_layout.takeAt(0)
            widget = item.widget() if item else None
            if widget:
                widget.deleteLater()

        if overdue:
            for item in overdue:
                reminder = self._create_reminder_item(
                    f"【已过期】{item['pet_name']} - {item['record'].vaccine_name}",
                    f"已过期 {item['days_overdue']} 天",
                    "#f44336",
                )
                self.reminder_layout.addWidget(reminder)

        if upcoming:
            for item in upcoming:
                reminder = self._create_reminder_item(
                    f"【即将到期】{item['pet_name']} - {item['record'].vaccine_name}",
                    f"还有 {item['days_remaining']} 天到期",
                    "#FF9800",
                )
                self.reminder_layout.addWidget(reminder)

        if not overdue and not upcoming:
            no_reminder = QLabel("暂无待办提醒")
            no_reminder.setStyleSheet("color: #999; padding: 20px;")
            no_reminder.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.reminder_layout.addWidget(no_reminder)

        # 更新最近记录区域
        while self.recent_layout.count():
            item = self.recent_layout.takeAt(0)
            widget = item.widget() if item else None
            if widget:
                widget.deleteLater()

        # 获取最近的记录
        recent_items: list[dict] = []
        for pet in pets:
            if pet.id is None:
                continue
            # 最近医疗记录
            medical_records = MedicalRecord.get_by_pet(pet.id)
            for record in medical_records[:2]:
                recent_items.append(
                    {
                        "type": "医疗",
                        "pet_name": pet.name,
                        "content": f"{record.hospital or '就诊'} - {record.diagnosis or record.symptoms or '检查'}",
                        "date": record.visit_date,
                    }
                )

            # 最近日常记录
            daily_records = DailyRecord.get_by_pet(pet.id, limit=2)
            for record in daily_records:
                recent_items.append(
                    {
                        "type": "日常",
                        "pet_name": pet.name,
                        "content": f"心情: {record.mood or '未记录'}, 运动: {record.exercise_duration or 0}分钟",
                        "date": record.record_date,
                    }
                )

        # 按日期排序取最近5条
        recent_items.sort(key=lambda x: x["date"] if x["date"] else "", reverse=True)

        if recent_items:
            for item in recent_items[:5]:
                record_widget = self._create_recent_item(
                    f"[{item['type']}] {item['pet_name']}",
                    item["content"],
                    str(item["date"]) if item["date"] else "",
                )
                self.recent_layout.addWidget(record_widget)
        else:
            no_record = QLabel("暂无记录")
            no_record.setStyleSheet("color: #999; padding: 20px;")
            no_record.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.recent_layout.addWidget(no_record)

    def _create_reminder_item(self, title: str, subtitle: str, color: str) -> QFrame:
        """创建提醒项"""
        frame = QFrame()
        frame.setStyleSheet(f"""
            QFrame {{
                background-color: #fafafa;
                border-radius: 4px;
                border-left: 3px solid {color};
                padding: 10px;
                margin: 5px 0;
            }}
        """)

        layout = QHBoxLayout(frame)

        left_layout = QVBoxLayout()
        title_label = QLabel(title)
        title_label.setStyleSheet("font-weight: bold; color: #333;")
        left_layout.addWidget(title_label)

        subtitle_label = QLabel(subtitle)
        subtitle_label.setStyleSheet(f"color: {color}; font-size: 12px;")
        left_layout.addWidget(subtitle_label)

        layout.addLayout(left_layout)
        layout.addStretch()

        return frame

    def _create_recent_item(self, title: str, content: str, date: str) -> QFrame:
        """创建最近记录项"""
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background-color: #fafafa;
                border-radius: 4px;
                padding: 10px;
                margin: 5px 0;
            }
        """)

        layout = QHBoxLayout(frame)

        left_layout = QVBoxLayout()
        title_label = QLabel(title)
        title_label.setStyleSheet("font-weight: bold; color: #333;")
        left_layout.addWidget(title_label)

        content_label = QLabel(content)
        content_label.setStyleSheet("color: #666; font-size: 12px;")
        left_layout.addWidget(content_label)

        layout.addLayout(left_layout)
        layout.addStretch()

        date_label = QLabel(date)
        date_label.setStyleSheet("color: #999; font-size: 12px;")
        layout.addWidget(date_label)

        return frame

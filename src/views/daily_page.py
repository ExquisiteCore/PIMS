"""
日常记录管理页面
"""

from datetime import date

from PyQt5.QtCore import QDate, Qt
from PyQt5.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDateEdit,
    QDialog,
    QDoubleSpinBox,
    QFormLayout,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from ..models.daily_record import DailyRecord


class DailyPage(QWidget):
    """日常记录管理页面"""

    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self._init_ui()

    def _init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        # 提示信息
        self.tip_label = QLabel()
        self.tip_label.setStyleSheet("color: #666; font-size: 14px; padding: 10px;")
        layout.addWidget(self.tip_label)

        # 工具栏
        toolbar = QFrame()
        toolbar.setStyleSheet(
            "background-color: white; border-radius: 8px; padding: 10px;"
        )
        toolbar_layout = QHBoxLayout(toolbar)

        add_btn = QPushButton("添加今日记录")
        add_btn.setStyleSheet("background-color: #4CAF50;")
        add_btn.clicked.connect(self._add_record)
        toolbar_layout.addWidget(add_btn)

        edit_btn = QPushButton("编辑")
        edit_btn.setStyleSheet("background-color: #2196F3;")
        edit_btn.clicked.connect(self._edit_record)
        toolbar_layout.addWidget(edit_btn)

        delete_btn = QPushButton("删除")
        delete_btn.setStyleSheet("background-color: #f44336;")
        delete_btn.clicked.connect(self._delete_record)
        toolbar_layout.addWidget(delete_btn)

        toolbar_layout.addStretch()

        # 日期筛选
        toolbar_layout.addWidget(QLabel("筛选:"))

        self.start_date = QDateEdit()
        self.start_date.setCalendarPopup(True)
        self.start_date.setDate(QDate.currentDate().addDays(-30))
        self.start_date.setDisplayFormat("yyyy-MM-dd")
        toolbar_layout.addWidget(self.start_date)

        toolbar_layout.addWidget(QLabel("至"))

        self.end_date = QDateEdit()
        self.end_date.setCalendarPopup(True)
        self.end_date.setDate(QDate.currentDate())
        self.end_date.setDisplayFormat("yyyy-MM-dd")
        toolbar_layout.addWidget(self.end_date)

        filter_btn = QPushButton("查询")
        filter_btn.clicked.connect(self._filter_records)
        toolbar_layout.addWidget(filter_btn)

        layout.addWidget(toolbar)

        # 记录表格
        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels(
            [
                "ID",
                "日期",
                "食物",
                "进食量(g)",
                "饮水量(ml)",
                "运动时长(分)",
                "排便",
                "心情",
                "体重(kg)",
            ]
        )
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeToContents
        )
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border-radius: 8px;
            }
            QTableWidget::item:alternate {
                background-color: #f9f9f9;
            }
        """)
        self.table.doubleClicked.connect(self._edit_record)

        layout.addWidget(self.table)

        self.refresh()

    def refresh(self):
        """刷新数据"""
        pet = self.main_window.current_pet

        if not pet:
            self.tip_label.setText('请先在顶部选择一个宠物，或前往"宠物管理"添加宠物')
            self.table.setRowCount(0)
            return

        self.tip_label.setText(f"当前宠物: {pet.name}")
        records = DailyRecord.get_by_pet(pet.id, limit=100)
        self._display_records(records)

    def _filter_records(self):
        """筛选记录"""
        pet = self.main_window.current_pet
        if not pet:
            return

        start = self.start_date.date()
        end = self.end_date.date()

        records = DailyRecord.get_by_date_range(
            pet.id,
            date(start.year(), start.month(), start.day()),
            date(end.year(), end.month(), end.day()),
        )
        self._display_records(records)

    def _display_records(self, records: list):
        """显示记录列表"""
        self.table.setRowCount(len(records))

        for row, record in enumerate(records):
            self.table.setItem(row, 0, QTableWidgetItem(str(record.id)))
            self.table.setItem(
                row,
                1,
                QTableWidgetItem(str(record.record_date) if record.record_date else ""),
            )
            self.table.setItem(row, 2, QTableWidgetItem(record.food_type or ""))
            self.table.setItem(
                row,
                3,
                QTableWidgetItem(str(record.food_amount) if record.food_amount else ""),
            )
            self.table.setItem(
                row,
                4,
                QTableWidgetItem(
                    str(record.water_amount) if record.water_amount else ""
                ),
            )
            self.table.setItem(
                row,
                5,
                QTableWidgetItem(
                    str(record.exercise_duration) if record.exercise_duration else ""
                ),
            )

            defecation = "正常" if record.defecation_normal else "异常"
            defecation_item = QTableWidgetItem(defecation)
            if not record.defecation_normal:
                defecation_item.setForeground(Qt.red)
            self.table.setItem(row, 6, defecation_item)

            self.table.setItem(row, 7, QTableWidgetItem(record.mood or ""))
            self.table.setItem(
                row, 8, QTableWidgetItem(str(record.weight) if record.weight else "")
            )

    def _get_selected_record_id(self) -> int:
        """获取选中的记录ID"""
        selected = self.table.selectedItems()
        if selected:
            row = selected[0].row()
            return int(self.table.item(row, 0).text())
        return None

    def _add_record(self):
        """添加记录"""
        pet = self.main_window.current_pet
        if not pet:
            QMessageBox.warning(self, "提示", "请先选择一个宠物")
            return

        # 检查今天是否已有记录
        today_record = DailyRecord.get_by_date(pet.id, date.today())
        if today_record:
            reply = QMessageBox.question(
                self,
                "提示",
                "今天已有记录，是否编辑今天的记录？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,  # type: ignore[arg-type]
                QMessageBox.StandardButton.Yes,
            )
            if reply == QMessageBox.StandardButton.Yes:
                dialog = DailyRecordDialog(self, today_record)
                if dialog.exec_() == QDialog.Accepted:
                    self._save_record(today_record, dialog.get_data())
            return

        dialog = DailyRecordDialog(self, None)
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_data()
            record = DailyRecord(
                pet_id=pet.id,
                record_date=data["record_date"],
                food_type=data["food_type"],
                food_amount=data["food_amount"],
                water_amount=data["water_amount"],
                exercise_duration=data["exercise_duration"],
                exercise_type=data["exercise_type"],
                defecation_normal=data["defecation_normal"],
                defecation_notes=data["defecation_notes"],
                weight=data["weight"],
                mood=data["mood"],
                notes=data["notes"],
            )
            if record.save():
                QMessageBox.information(self, "成功", "添加记录成功")
                self.refresh()
            else:
                QMessageBox.warning(self, "错误", "添加记录失败")

    def _edit_record(self):
        """编辑记录"""
        record_id = self._get_selected_record_id()
        if not record_id:
            QMessageBox.warning(self, "提示", "请先选择一条记录")
            return

        record = DailyRecord.get_by_id(record_id)
        if not record:
            QMessageBox.warning(self, "错误", "记录不存在")
            return

        dialog = DailyRecordDialog(self, record)
        if dialog.exec_() == QDialog.Accepted:
            self._save_record(record, dialog.get_data())

    def _save_record(self, record: DailyRecord, data: dict):
        """保存记录"""
        record.record_date = data["record_date"]
        record.food_type = data["food_type"]
        record.food_amount = data["food_amount"]
        record.water_amount = data["water_amount"]
        record.exercise_duration = data["exercise_duration"]
        record.exercise_type = data["exercise_type"]
        record.defecation_normal = data["defecation_normal"]
        record.defecation_notes = data["defecation_notes"]
        record.weight = data["weight"]
        record.mood = data["mood"]
        record.notes = data["notes"]

        if record.save():
            QMessageBox.information(self, "成功", "更新记录成功")
            self.refresh()
        else:
            QMessageBox.warning(self, "错误", "更新记录失败")

    def _delete_record(self):
        """删除记录"""
        record_id = self._get_selected_record_id()
        if not record_id:
            QMessageBox.warning(self, "提示", "请先选择一条记录")
            return

        record = DailyRecord.get_by_id(record_id)
        if not record:
            return

        reply = QMessageBox.question(
            self,
            "确认删除",
            "确定要删除这条日常记录吗？\n此操作不可撤销！",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,  # type: ignore[arg-type]
            QMessageBox.StandardButton.No,
        )

        if reply == QMessageBox.StandardButton.Yes:
            if record.delete():
                QMessageBox.information(self, "成功", "删除成功")
                self.refresh()
            else:
                QMessageBox.warning(self, "错误", "删除失败")


class DailyRecordDialog(QDialog):
    """日常记录编辑对话框"""

    FOOD_OPTIONS = ["干粮", "湿粮", "罐头", "自制", "混合", "其他"]
    EXERCISE_OPTIONS = ["散步", "跑步", "玩耍", "游泳", "其他"]
    MOOD_OPTIONS = ["开心", "正常", "低落", "焦虑", "生病"]

    def __init__(self, parent, record: DailyRecord = None):
        super().__init__(parent)
        self.record = record

        self.setWindowTitle("编辑日常记录" if record else "添加日常记录")
        self.setFixedSize(550, 600)
        self._init_ui()

        if record:
            self._load_data()

    def _init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)

        # 日期
        date_layout = QHBoxLayout()
        date_layout.addWidget(QLabel("日期:"))
        self.record_date = QDateEdit()
        self.record_date.setCalendarPopup(True)
        self.record_date.setDate(QDate.currentDate())
        self.record_date.setDisplayFormat("yyyy-MM-dd")
        date_layout.addWidget(self.record_date)
        date_layout.addStretch()
        layout.addLayout(date_layout)

        # 饮食信息组
        food_group = QGroupBox("饮食情况")
        food_layout = QFormLayout(food_group)
        food_layout.setSpacing(10)

        self.food_type = QComboBox()
        self.food_type.addItems(self.FOOD_OPTIONS)
        self.food_type.setEditable(True)
        food_layout.addRow("食物类型:", self.food_type)

        self.food_amount = QDoubleSpinBox()
        self.food_amount.setRange(0, 5000)
        self.food_amount.setSuffix(" g")
        food_layout.addRow("进食量:", self.food_amount)

        self.water_amount = QDoubleSpinBox()
        self.water_amount.setRange(0, 5000)
        self.water_amount.setSuffix(" ml")
        food_layout.addRow("饮水量:", self.water_amount)

        layout.addWidget(food_group)

        # 运动信息组
        exercise_group = QGroupBox("运动情况")
        exercise_layout = QFormLayout(exercise_group)
        exercise_layout.setSpacing(10)

        self.exercise_type = QComboBox()
        self.exercise_type.addItems(self.EXERCISE_OPTIONS)
        self.exercise_type.setEditable(True)
        exercise_layout.addRow("运动类型:", self.exercise_type)

        self.exercise_duration = QSpinBox()
        self.exercise_duration.setRange(0, 480)
        self.exercise_duration.setSuffix(" 分钟")
        exercise_layout.addRow("运动时长:", self.exercise_duration)

        layout.addWidget(exercise_group)

        # 健康信息组
        health_group = QGroupBox("健康状况")
        health_layout = QFormLayout(health_group)
        health_layout.setSpacing(10)

        self.defecation_normal = QCheckBox("正常")
        self.defecation_normal.setChecked(True)
        health_layout.addRow("排便情况:", self.defecation_normal)

        self.defecation_notes = QLineEdit()
        self.defecation_notes.setPlaceholderText("排便异常说明...")
        health_layout.addRow("排便备注:", self.defecation_notes)

        self.weight = QDoubleSpinBox()
        self.weight.setRange(0, 500)
        self.weight.setDecimals(2)
        self.weight.setSuffix(" kg")
        health_layout.addRow("体重:", self.weight)

        self.mood = QComboBox()
        self.mood.addItems(self.MOOD_OPTIONS)
        health_layout.addRow("心情:", self.mood)

        layout.addWidget(health_group)

        # 备注
        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("其他备注信息...")
        self.notes_input.setMaximumHeight(60)
        layout.addWidget(QLabel("备注:"))
        layout.addWidget(self.notes_input)

        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        cancel_btn = QPushButton("取消")
        cancel_btn.setStyleSheet("background-color: #f5f5f5; color: #333;")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        save_btn = QPushButton("保存")
        save_btn.clicked.connect(self.accept)
        btn_layout.addWidget(save_btn)

        layout.addLayout(btn_layout)

    def _load_data(self):
        """加载记录数据"""
        if self.record.record_date:
            if isinstance(self.record.record_date, str):
                self.record_date.setDate(
                    QDate.fromString(self.record.record_date, "yyyy-MM-dd")
                )
            else:
                self.record_date.setDate(
                    QDate(
                        self.record.record_date.year,
                        self.record.record_date.month,
                        self.record.record_date.day,
                    )
                )

        if self.record.food_type:
            index = self.food_type.findText(self.record.food_type)
            if index >= 0:
                self.food_type.setCurrentIndex(index)
            else:
                self.food_type.setEditText(self.record.food_type)

        if self.record.food_amount:
            self.food_amount.setValue(self.record.food_amount)

        if self.record.water_amount:
            self.water_amount.setValue(self.record.water_amount)

        if self.record.exercise_type:
            index = self.exercise_type.findText(self.record.exercise_type)
            if index >= 0:
                self.exercise_type.setCurrentIndex(index)
            else:
                self.exercise_type.setEditText(self.record.exercise_type)

        if self.record.exercise_duration:
            self.exercise_duration.setValue(self.record.exercise_duration)

        self.defecation_normal.setChecked(bool(self.record.defecation_normal))
        self.defecation_notes.setText(self.record.defecation_notes or "")

        if self.record.weight:
            self.weight.setValue(self.record.weight)

        if self.record.mood:
            index = self.mood.findText(self.record.mood)
            if index >= 0:
                self.mood.setCurrentIndex(index)

        self.notes_input.setPlainText(self.record.notes or "")

    def get_data(self) -> dict:
        """获取表单数据"""
        rec_date = self.record_date.date()

        return {
            "record_date": date(rec_date.year(), rec_date.month(), rec_date.day()),
            "food_type": self.food_type.currentText().strip(),
            "food_amount": self.food_amount.value()
            if self.food_amount.value() > 0
            else None,
            "water_amount": self.water_amount.value()
            if self.water_amount.value() > 0
            else None,
            "exercise_type": self.exercise_type.currentText().strip(),
            "exercise_duration": self.exercise_duration.value()
            if self.exercise_duration.value() > 0
            else None,
            "defecation_normal": 1 if self.defecation_normal.isChecked() else 0,
            "defecation_notes": self.defecation_notes.text().strip(),
            "weight": self.weight.value() if self.weight.value() > 0 else None,
            "mood": self.mood.currentText(),
            "notes": self.notes_input.toPlainText().strip(),
        }

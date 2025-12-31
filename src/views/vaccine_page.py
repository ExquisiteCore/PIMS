"""
疫苗驱虫管理页面
"""

from datetime import date, timedelta

from PyQt5.QtCore import QDate, Qt
from PyQt5.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDateEdit,
    QDialog,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from ..models.vaccine_record import VaccineRecord


class VaccinePage(QWidget):
    """疫苗驱虫管理页面"""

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

        # 提醒区域
        self.reminder_frame = QFrame()
        self.reminder_frame.setStyleSheet("""
            QFrame {
                background-color: #fff3e0;
                border: 1px solid #ffcc80;
                border-radius: 8px;
                padding: 15px;
            }
        """)
        self.reminder_layout = QVBoxLayout(self.reminder_frame)
        layout.addWidget(self.reminder_frame)

        # 标签页
        tab_widget = QTabWidget()

        # 疫苗记录标签页
        vaccine_tab = QWidget()
        vaccine_layout = QVBoxLayout(vaccine_tab)

        vaccine_toolbar = self._create_toolbar("vaccine")
        vaccine_layout.addWidget(vaccine_toolbar)

        self.vaccine_table = self._create_table()
        vaccine_layout.addWidget(self.vaccine_table)

        tab_widget.addTab(vaccine_tab, "疫苗接种")

        # 驱虫记录标签页
        deworming_tab = QWidget()
        deworming_layout = QVBoxLayout(deworming_tab)

        deworming_toolbar = self._create_toolbar("deworming")
        deworming_layout.addWidget(deworming_toolbar)

        self.deworming_table = self._create_table()
        deworming_layout.addWidget(self.deworming_table)

        tab_widget.addTab(deworming_tab, "驱虫记录")

        layout.addWidget(tab_widget)

        self.refresh()

    def _create_toolbar(self, record_type: str) -> QFrame:
        """创建工具栏"""
        toolbar = QFrame()
        toolbar.setStyleSheet(
            "background-color: white; border-radius: 8px; padding: 10px;"
        )
        toolbar_layout = QHBoxLayout(toolbar)

        type_name = "疫苗" if record_type == "vaccine" else "驱虫"

        add_btn = QPushButton(f"添加{type_name}记录")
        add_btn.setStyleSheet("background-color: #4CAF50;")
        add_btn.clicked.connect(lambda: self._add_record(record_type))
        toolbar_layout.addWidget(add_btn)

        edit_btn = QPushButton("编辑")
        edit_btn.setStyleSheet("background-color: #2196F3;")
        edit_btn.clicked.connect(lambda: self._edit_record(record_type))
        toolbar_layout.addWidget(edit_btn)

        delete_btn = QPushButton("删除")
        delete_btn.setStyleSheet("background-color: #f44336;")
        delete_btn.clicked.connect(lambda: self._delete_record(record_type))
        toolbar_layout.addWidget(delete_btn)

        toolbar_layout.addStretch()

        return toolbar

    def _create_table(self) -> QTableWidget:
        """创建表格"""
        table = QTableWidget()
        table.setColumnCount(7)
        table.setHorizontalHeaderLabels(
            ["ID", "名称", "接种日期", "下次日期", "周期(天)", "医院", "提醒"]
        )
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        table.setSelectionBehavior(QTableWidget.SelectRows)
        table.setSelectionMode(QTableWidget.SingleSelection)
        table.setAlternatingRowColors(True)
        table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border-radius: 8px;
            }
            QTableWidget::item:alternate {
                background-color: #f9f9f9;
            }
        """)
        return table

    def refresh(self):
        """刷新数据"""
        pet = self.main_window.current_pet

        if not pet:
            self.tip_label.setText('请先在顶部选择一个宠物，或前往"宠物管理"添加宠物')
            self.vaccine_table.setRowCount(0)
            self.deworming_table.setRowCount(0)
            self._update_reminders([])
            return

        self.tip_label.setText(f"当前宠物: {pet.name}")

        # 刷新疫苗记录
        vaccine_records = VaccineRecord.get_by_pet(
            pet.id, VaccineRecord.RECORD_TYPE_VACCINE
        )
        self._display_records(self.vaccine_table, vaccine_records)

        # 刷新驱虫记录
        deworming_records = VaccineRecord.get_by_pet(
            pet.id, VaccineRecord.RECORD_TYPE_DEWORMING
        )
        self._display_records(self.deworming_table, deworming_records)

        # 更新提醒
        upcoming = VaccineRecord.get_upcoming_reminders(
            self.main_window.user.id, days=30
        )
        overdue = VaccineRecord.get_overdue_reminders(self.main_window.user.id)
        self._update_reminders(overdue + upcoming)

    def _display_records(self, table: QTableWidget, records: list):
        """显示记录列表"""
        table.setRowCount(len(records))

        today = date.today()

        for row, record in enumerate(records):
            table.setItem(row, 0, QTableWidgetItem(str(record.id)))
            table.setItem(row, 1, QTableWidgetItem(record.vaccine_name or ""))
            table.setItem(
                row,
                2,
                QTableWidgetItem(
                    str(record.vaccination_date) if record.vaccination_date else ""
                ),
            )

            next_date_item = QTableWidgetItem(
                str(record.next_date) if record.next_date else ""
            )
            # 高亮过期或即将到期的记录
            if record.next_date:
                next_dt = record.next_date
                if isinstance(next_dt, str):
                    next_dt = date.fromisoformat(next_dt)

                if next_dt < today:
                    next_date_item.setBackground(Qt.red)
                    next_date_item.setForeground(Qt.white)
                elif next_dt <= today + timedelta(days=7):
                    next_date_item.setBackground(Qt.yellow)

            table.setItem(row, 3, next_date_item)
            table.setItem(
                row,
                4,
                QTableWidgetItem(str(record.cycle_days) if record.cycle_days else ""),
            )
            table.setItem(row, 5, QTableWidgetItem(record.hospital or ""))
            table.setItem(
                row, 6, QTableWidgetItem("是" if record.reminder_enabled else "否")
            )

    def _update_reminders(self, reminders: list):
        """更新提醒区域"""
        # 清除旧内容
        while self.reminder_layout.count():
            item = self.reminder_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not reminders:
            self.reminder_frame.hide()
            return

        self.reminder_frame.show()

        title = QLabel("待处理提醒")
        title.setStyleSheet("font-weight: bold; font-size: 16px; color: #e65100;")
        self.reminder_layout.addWidget(title)

        for item in reminders:
            if "days_overdue" in item:
                text = f"【已过期 {item['days_overdue']} 天】{item['pet_name']} - {item['record'].vaccine_name}"
                color = "#d32f2f"
            else:
                text = f"【还有 {item['days_remaining']} 天】{item['pet_name']} - {item['record'].vaccine_name}"
                color = "#f57c00"

            label = QLabel(text)
            label.setStyleSheet(f"color: {color}; padding: 5px;")
            self.reminder_layout.addWidget(label)

    def _get_selected_record_id(self, record_type: str) -> int:
        """获取选中的记录ID"""
        table = self.vaccine_table if record_type == "vaccine" else self.deworming_table
        selected = table.selectedItems()
        if selected:
            row = selected[0].row()
            return int(table.item(row, 0).text())
        return None

    def _add_record(self, record_type: str):
        """添加记录"""
        pet = self.main_window.current_pet
        if not pet:
            QMessageBox.warning(self, "提示", "请先选择一个宠物")
            return

        dialog = VaccineRecordDialog(self, None, record_type)
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_data()
            record = VaccineRecord(
                pet_id=pet.id,
                record_type=record_type,
                vaccine_name=data["vaccine_name"],
                vaccination_date=data["vaccination_date"],
                next_date=data["next_date"],
                cycle_days=data["cycle_days"],
                hospital=data["hospital"],
                notes=data["notes"],
                reminder_enabled=data["reminder_enabled"],
            )
            if record.save():
                QMessageBox.information(self, "成功", "添加记录成功")
                self.refresh()
            else:
                QMessageBox.warning(self, "错误", "添加记录失败")

    def _edit_record(self, record_type: str):
        """编辑记录"""
        record_id = self._get_selected_record_id(record_type)
        if not record_id:
            QMessageBox.warning(self, "提示", "请先选择一条记录")
            return

        record = VaccineRecord.get_by_id(record_id)
        if not record:
            QMessageBox.warning(self, "错误", "记录不存在")
            return

        dialog = VaccineRecordDialog(self, record, record_type)
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_data()
            record.vaccine_name = data["vaccine_name"]
            record.vaccination_date = data["vaccination_date"]
            record.next_date = data["next_date"]
            record.cycle_days = data["cycle_days"]
            record.hospital = data["hospital"]
            record.notes = data["notes"]
            record.reminder_enabled = data["reminder_enabled"]

            if record.save():
                QMessageBox.information(self, "成功", "更新记录成功")
                self.refresh()
            else:
                QMessageBox.warning(self, "错误", "更新记录失败")

    def _delete_record(self, record_type: str):
        """删除记录"""
        record_id = self._get_selected_record_id(record_type)
        if not record_id:
            QMessageBox.warning(self, "提示", "请先选择一条记录")
            return

        record = VaccineRecord.get_by_id(record_id)
        if not record:
            return

        type_name = "疫苗" if record_type == "vaccine" else "驱虫"
        reply = QMessageBox.question(
            self,
            "确认删除",
            f"确定要删除这条{type_name}记录吗？\n此操作不可撤销！",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,  # type: ignore[arg-type]
            QMessageBox.StandardButton.No,
        )

        if reply == QMessageBox.StandardButton.Yes:
            if record.delete():
                QMessageBox.information(self, "成功", "删除成功")
                self.refresh()
            else:
                QMessageBox.warning(self, "错误", "删除失败")


class VaccineRecordDialog(QDialog):
    """疫苗/驱虫记录编辑对话框"""

    VACCINE_OPTIONS = ["狂犬疫苗", "猫三联", "犬五联", "犬七联", "传染性腹膜炎", "其他"]
    DEWORMING_OPTIONS = ["体内驱虫", "体外驱虫", "内外同驱", "其他"]

    def __init__(
        self, parent, record: VaccineRecord = None, record_type: str = "vaccine"
    ):
        super().__init__(parent)
        self.record = record
        self.record_type = record_type

        type_name = "疫苗" if record_type == "vaccine" else "驱虫"
        self.setWindowTitle(
            f"编辑{type_name}记录" if record else f"添加{type_name}记录"
        )
        self.setFixedSize(450, 450)
        self._init_ui()

        if record:
            self._load_data()

    def _init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)

        type_name = "疫苗" if self.record_type == "vaccine" else "驱虫"
        options = (
            self.VACCINE_OPTIONS
            if self.record_type == "vaccine"
            else self.DEWORMING_OPTIONS
        )

        # 表单
        form = QFormLayout()
        form.setSpacing(15)

        self.name_combo = QComboBox()
        self.name_combo.addItems(options)
        self.name_combo.setEditable(True)
        form.addRow(f"{type_name}名称 *:", self.name_combo)

        self.vaccination_date = QDateEdit()
        self.vaccination_date.setCalendarPopup(True)
        self.vaccination_date.setDate(QDate.currentDate())
        self.vaccination_date.setDisplayFormat("yyyy-MM-dd")
        form.addRow("接种日期 *:", self.vaccination_date)

        self.cycle_input = QSpinBox()
        self.cycle_input.setRange(0, 365)
        self.cycle_input.setValue(30 if self.record_type == "deworming" else 365)
        self.cycle_input.setSuffix(" 天")
        self.cycle_input.valueChanged.connect(self._update_next_date)
        form.addRow("周期:", self.cycle_input)

        self.next_date = QDateEdit()
        self.next_date.setCalendarPopup(True)
        self.next_date.setDisplayFormat("yyyy-MM-dd")
        self._update_next_date()
        form.addRow("下次日期:", self.next_date)

        self.hospital_input = QLineEdit()
        self.hospital_input.setPlaceholderText("接种医院")
        form.addRow("医院:", self.hospital_input)

        self.reminder_check = QCheckBox("开启到期提醒")
        self.reminder_check.setChecked(True)
        form.addRow("", self.reminder_check)

        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("备注信息...")
        self.notes_input.setMaximumHeight(80)
        form.addRow("备注:", self.notes_input)

        layout.addLayout(form)

        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        cancel_btn = QPushButton("取消")
        cancel_btn.setStyleSheet("background-color: #f5f5f5; color: #333;")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        save_btn = QPushButton("保存")
        save_btn.clicked.connect(self._save)
        btn_layout.addWidget(save_btn)

        layout.addLayout(btn_layout)

    def _update_next_date(self):
        """更新下次日期"""
        cycle = self.cycle_input.value()
        if cycle > 0:
            current = self.vaccination_date.date()
            next_date = current.addDays(cycle)
            self.next_date.setDate(next_date)

    def _load_data(self):
        """加载记录数据"""
        if self.record.vaccine_name:
            index = self.name_combo.findText(self.record.vaccine_name)
            if index >= 0:
                self.name_combo.setCurrentIndex(index)
            else:
                self.name_combo.setEditText(self.record.vaccine_name)

        if self.record.vaccination_date:
            if isinstance(self.record.vaccination_date, str):
                self.vaccination_date.setDate(
                    QDate.fromString(self.record.vaccination_date, "yyyy-MM-dd")
                )
            else:
                self.vaccination_date.setDate(
                    QDate(
                        self.record.vaccination_date.year,
                        self.record.vaccination_date.month,
                        self.record.vaccination_date.day,
                    )
                )

        if self.record.cycle_days:
            self.cycle_input.setValue(self.record.cycle_days)

        if self.record.next_date:
            if isinstance(self.record.next_date, str):
                self.next_date.setDate(
                    QDate.fromString(self.record.next_date, "yyyy-MM-dd")
                )
            else:
                self.next_date.setDate(
                    QDate(
                        self.record.next_date.year,
                        self.record.next_date.month,
                        self.record.next_date.day,
                    )
                )

        self.hospital_input.setText(self.record.hospital or "")
        self.reminder_check.setChecked(bool(self.record.reminder_enabled))
        self.notes_input.setPlainText(self.record.notes or "")

    def _save(self):
        """保存"""
        name = self.name_combo.currentText().strip()
        if not name:
            type_name = "疫苗" if self.record_type == "vaccine" else "驱虫"
            QMessageBox.warning(self, "提示", f"请输入{type_name}名称")
            return

        self.accept()

    def get_data(self) -> dict:
        """获取表单数据"""
        vacc = self.vaccination_date.date()
        next_dt = self.next_date.date()

        return {
            "vaccine_name": self.name_combo.currentText().strip(),
            "vaccination_date": date(vacc.year(), vacc.month(), vacc.day()),
            "next_date": date(next_dt.year(), next_dt.month(), next_dt.day())
            if self.cycle_input.value() > 0
            else None,
            "cycle_days": self.cycle_input.value()
            if self.cycle_input.value() > 0
            else None,
            "hospital": self.hospital_input.text().strip(),
            "notes": self.notes_input.toPlainText().strip(),
            "reminder_enabled": 1 if self.reminder_check.isChecked() else 0,
        }

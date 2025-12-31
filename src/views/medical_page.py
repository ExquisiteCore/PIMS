"""
医疗记录管理页面
"""

from datetime import date

from PyQt5.QtCore import QDate
from PyQt5.QtWidgets import (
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
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from ..models.medical_record import MedicalRecord


class MedicalPage(QWidget):
    """医疗记录管理页面"""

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

        add_btn = QPushButton("添加记录")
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
        self.start_date.setDate(QDate.currentDate().addMonths(-6))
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
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels(
            ["ID", "就诊日期", "医院", "医生", "症状", "诊断", "用药", "费用"]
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
        records = MedicalRecord.get_by_pet(pet.id)
        self._display_records(records)

    def _filter_records(self):
        """筛选记录"""
        pet = self.main_window.current_pet
        if not pet:
            return

        start = self.start_date.date()
        end = self.end_date.date()

        records = MedicalRecord.get_by_date_range(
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
                QTableWidgetItem(str(record.visit_date) if record.visit_date else ""),
            )
            self.table.setItem(row, 2, QTableWidgetItem(record.hospital or ""))
            self.table.setItem(row, 3, QTableWidgetItem(record.doctor or ""))
            self.table.setItem(row, 4, QTableWidgetItem(record.symptoms or ""))
            self.table.setItem(row, 5, QTableWidgetItem(record.diagnosis or ""))
            self.table.setItem(row, 6, QTableWidgetItem(record.medication or ""))
            self.table.setItem(
                row, 7, QTableWidgetItem(f"¥{record.cost:.2f}" if record.cost else "")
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

        dialog = MedicalRecordDialog(self, None)
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_data()
            record = MedicalRecord(
                pet_id=pet.id,
                visit_date=data["visit_date"],
                hospital=data["hospital"],
                doctor=data["doctor"],
                symptoms=data["symptoms"],
                diagnosis=data["diagnosis"],
                treatment=data["treatment"],
                medication=data["medication"],
                examination_results=data["examination_results"],
                cost=data["cost"],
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

        record = MedicalRecord.get_by_id(record_id)
        if not record:
            QMessageBox.warning(self, "错误", "记录不存在")
            return

        dialog = MedicalRecordDialog(self, record)
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_data()
            record.visit_date = data["visit_date"]
            record.hospital = data["hospital"]
            record.doctor = data["doctor"]
            record.symptoms = data["symptoms"]
            record.diagnosis = data["diagnosis"]
            record.treatment = data["treatment"]
            record.medication = data["medication"]
            record.examination_results = data["examination_results"]
            record.cost = data["cost"]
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

        record = MedicalRecord.get_by_id(record_id)
        if not record:
            return

        reply = QMessageBox.question(
            self,
            "确认删除",
            "确定要删除这条医疗记录吗？\n此操作不可撤销！",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,  # type: ignore[arg-type]
            QMessageBox.StandardButton.No,
        )

        if reply == QMessageBox.StandardButton.Yes:
            if record.delete():
                QMessageBox.information(self, "成功", "删除成功")
                self.refresh()
            else:
                QMessageBox.warning(self, "错误", "删除失败")


class MedicalRecordDialog(QDialog):
    """医疗记录编辑对话框"""

    def __init__(self, parent, record: MedicalRecord = None):
        super().__init__(parent)
        self.record = record

        self.setWindowTitle("编辑医疗记录" if record else "添加医疗记录")
        self.setFixedSize(600, 650)
        self._init_ui()

        if record:
            self._load_data()

    def _init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)

        # 基本信息组
        basic_group = QGroupBox("基本信息")
        basic_layout = QFormLayout(basic_group)
        basic_layout.setSpacing(10)

        self.visit_date = QDateEdit()
        self.visit_date.setCalendarPopup(True)
        self.visit_date.setDate(QDate.currentDate())
        self.visit_date.setDisplayFormat("yyyy-MM-dd")
        basic_layout.addRow("就诊日期 *:", self.visit_date)

        self.hospital_input = QLineEdit()
        self.hospital_input.setPlaceholderText("就诊医院名称")
        basic_layout.addRow("医院:", self.hospital_input)

        self.doctor_input = QLineEdit()
        self.doctor_input.setPlaceholderText("主治医生姓名")
        basic_layout.addRow("医生:", self.doctor_input)

        layout.addWidget(basic_group)

        # 诊断信息组
        diagnosis_group = QGroupBox("诊断信息")
        diagnosis_layout = QFormLayout(diagnosis_group)
        diagnosis_layout.setSpacing(10)

        self.symptoms_input = QTextEdit()
        self.symptoms_input.setPlaceholderText("描述宠物的症状...")
        self.symptoms_input.setMaximumHeight(60)
        diagnosis_layout.addRow("症状:", self.symptoms_input)

        self.diagnosis_input = QLineEdit()
        self.diagnosis_input.setPlaceholderText("诊断结果")
        diagnosis_layout.addRow("诊断:", self.diagnosis_input)

        self.examination_input = QTextEdit()
        self.examination_input.setPlaceholderText("检查结果，如血常规、X光等...")
        self.examination_input.setMaximumHeight(60)
        diagnosis_layout.addRow("检查结果:", self.examination_input)

        layout.addWidget(diagnosis_group)

        # 治疗信息组
        treatment_group = QGroupBox("治疗信息")
        treatment_layout = QFormLayout(treatment_group)
        treatment_layout.setSpacing(10)

        self.treatment_input = QTextEdit()
        self.treatment_input.setPlaceholderText("治疗方案...")
        self.treatment_input.setMaximumHeight(60)
        treatment_layout.addRow("治疗方案:", self.treatment_input)

        self.medication_input = QTextEdit()
        self.medication_input.setPlaceholderText("用药情况，包括药名、剂量、频次...")
        self.medication_input.setMaximumHeight(60)
        treatment_layout.addRow("用药:", self.medication_input)

        self.cost_input = QDoubleSpinBox()
        self.cost_input.setRange(0, 100000)
        self.cost_input.setDecimals(2)
        self.cost_input.setPrefix("¥ ")
        treatment_layout.addRow("费用:", self.cost_input)

        layout.addWidget(treatment_group)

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
        if self.record.visit_date:
            if isinstance(self.record.visit_date, str):
                self.visit_date.setDate(
                    QDate.fromString(self.record.visit_date, "yyyy-MM-dd")
                )
            else:
                self.visit_date.setDate(
                    QDate(
                        self.record.visit_date.year,
                        self.record.visit_date.month,
                        self.record.visit_date.day,
                    )
                )

        self.hospital_input.setText(self.record.hospital or "")
        self.doctor_input.setText(self.record.doctor or "")
        self.symptoms_input.setPlainText(self.record.symptoms or "")
        self.diagnosis_input.setText(self.record.diagnosis or "")
        self.examination_input.setPlainText(self.record.examination_results or "")
        self.treatment_input.setPlainText(self.record.treatment or "")
        self.medication_input.setPlainText(self.record.medication or "")

        if self.record.cost:
            self.cost_input.setValue(self.record.cost)

        self.notes_input.setPlainText(self.record.notes or "")

    def get_data(self) -> dict:
        """获取表单数据"""
        visit = self.visit_date.date()
        return {
            "visit_date": date(visit.year(), visit.month(), visit.day()),
            "hospital": self.hospital_input.text().strip(),
            "doctor": self.doctor_input.text().strip(),
            "symptoms": self.symptoms_input.toPlainText().strip(),
            "diagnosis": self.diagnosis_input.text().strip(),
            "treatment": self.treatment_input.toPlainText().strip(),
            "medication": self.medication_input.toPlainText().strip(),
            "examination_results": self.examination_input.toPlainText().strip(),
            "cost": self.cost_input.value() if self.cost_input.value() > 0 else None,
            "notes": self.notes_input.toPlainText().strip(),
        }

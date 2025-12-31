"""
宠物管理页面
"""

import os
import shutil
from datetime import date

from PyQt5.QtCore import QDate
from PyQt5.QtWidgets import (
    QComboBox,
    QDateEdit,
    QDialog,
    QDoubleSpinBox,
    QFileDialog,
    QFormLayout,
    QFrame,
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

from ..models.pet import Pet


class PetPage(QWidget):
    """宠物管理页面"""

    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self._init_ui()

    def _init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        # 工具栏
        toolbar = QFrame()
        toolbar.setStyleSheet(
            "background-color: white; border-radius: 8px; padding: 10px;"
        )
        toolbar_layout = QHBoxLayout(toolbar)

        add_btn = QPushButton("添加宠物")
        add_btn.setStyleSheet("background-color: #4CAF50;")
        add_btn.clicked.connect(self._add_pet)
        toolbar_layout.addWidget(add_btn)

        edit_btn = QPushButton("编辑")
        edit_btn.setStyleSheet("background-color: #2196F3;")
        edit_btn.clicked.connect(self._edit_pet)
        toolbar_layout.addWidget(edit_btn)

        delete_btn = QPushButton("删除")
        delete_btn.setStyleSheet("background-color: #f44336;")
        delete_btn.clicked.connect(self._delete_pet)
        toolbar_layout.addWidget(delete_btn)

        toolbar_layout.addStretch()

        # 搜索框
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("搜索宠物...")
        self.search_input.setMaximumWidth(250)
        self.search_input.textChanged.connect(self._search_pets)
        toolbar_layout.addWidget(self.search_input)

        layout.addWidget(toolbar)

        # 宠物列表表格
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels(
            ["ID", "昵称", "物种", "品种", "性别", "年龄", "体重(kg)", "备注"]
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
        self.table.doubleClicked.connect(self._edit_pet)

        layout.addWidget(self.table)

        self.refresh()

    def refresh(self):
        """刷新数据"""
        pets = Pet.get_by_user(self.main_window.user.id)
        self._display_pets(pets)

    def _display_pets(self, pets: list):
        """显示宠物列表"""
        self.table.setRowCount(len(pets))

        for row, pet in enumerate(pets):
            self.table.setItem(row, 0, QTableWidgetItem(str(pet.id)))
            self.table.setItem(row, 1, QTableWidgetItem(pet.name or ""))
            self.table.setItem(row, 2, QTableWidgetItem(pet.species or ""))
            self.table.setItem(row, 3, QTableWidgetItem(pet.breed or ""))
            self.table.setItem(row, 4, QTableWidgetItem(pet.gender or ""))
            self.table.setItem(row, 5, QTableWidgetItem(pet.get_age()))
            self.table.setItem(
                row, 6, QTableWidgetItem(str(pet.weight) if pet.weight else "")
            )
            self.table.setItem(row, 7, QTableWidgetItem(pet.notes or ""))

    def _search_pets(self, keyword: str):
        """搜索宠物"""
        if keyword.strip():
            pets = Pet.search(self.main_window.user.id, keyword)
        else:
            pets = Pet.get_by_user(self.main_window.user.id)
        self._display_pets(pets)

    def _get_selected_pet_id(self) -> int:
        """获取选中的宠物ID"""
        selected = self.table.selectedItems()
        if selected:
            row = selected[0].row()
            return int(self.table.item(row, 0).text())
        return None

    def _add_pet(self):
        """添加宠物"""
        dialog = PetDialog(self, None)
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_data()
            pet = Pet(
                user_id=self.main_window.user.id,
                name=data["name"],
                species=data["species"],
                breed=data["breed"],
                gender=data["gender"],
                birth_date=data["birth_date"],
                weight=data["weight"],
                photo_path=data["photo_path"],
                notes=data["notes"],
            )
            if pet.save():
                QMessageBox.information(self, "成功", "添加宠物成功")
                self.refresh()
                self.main_window.refresh_all()
            else:
                QMessageBox.warning(self, "错误", "添加宠物失败")

    def _edit_pet(self):
        """编辑宠物"""
        pet_id = self._get_selected_pet_id()
        if not pet_id:
            QMessageBox.warning(self, "提示", "请先选择一个宠物")
            return

        pet = Pet.get_by_id(pet_id)
        if not pet:
            QMessageBox.warning(self, "错误", "宠物不存在")
            return

        dialog = PetDialog(self, pet)
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_data()
            pet.name = data["name"]
            pet.species = data["species"]
            pet.breed = data["breed"]
            pet.gender = data["gender"]
            pet.birth_date = data["birth_date"]
            pet.weight = data["weight"]
            pet.photo_path = data["photo_path"]
            pet.notes = data["notes"]

            if pet.save():
                QMessageBox.information(self, "成功", "更新宠物信息成功")
                self.refresh()
                self.main_window.refresh_all()
            else:
                QMessageBox.warning(self, "错误", "更新宠物信息失败")

    def _delete_pet(self):
        """删除宠物"""
        pet_id = self._get_selected_pet_id()
        if not pet_id:
            QMessageBox.warning(self, "提示", "请先选择一个宠物")
            return

        pet = Pet.get_by_id(pet_id)
        if not pet:
            return

        reply = QMessageBox.question(
            self,
            "确认删除",
            f"确定要删除宠物 {pet.name} 吗？\n删除后所有相关记录也将被删除，此操作不可撤销！",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,  # type: ignore[arg-type]
            QMessageBox.StandardButton.No,
        )

        if reply == QMessageBox.StandardButton.Yes:
            if pet.delete():
                QMessageBox.information(self, "成功", "删除成功")
                self.refresh()
                self.main_window.refresh_all()
            else:
                QMessageBox.warning(self, "错误", "删除失败")


class PetDialog(QDialog):
    """宠物编辑对话框"""

    SPECIES_OPTIONS = ["猫", "狗", "兔子", "仓鼠", "鸟", "鱼", "其他"]
    GENDER_OPTIONS = ["公", "母", "未知"]

    def __init__(self, parent, pet: Pet = None):
        super().__init__(parent)
        self.pet = pet
        self.photo_path = pet.photo_path if pet else None

        self.setWindowTitle("编辑宠物" if pet else "添加宠物")
        self.setFixedSize(500, 550)
        self._init_ui()

        if pet:
            self._load_data()

    def _init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)

        # 表单
        form = QFormLayout()
        form.setSpacing(15)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("请输入宠物昵称")
        form.addRow("昵称 *:", self.name_input)

        self.species_combo = QComboBox()
        self.species_combo.addItems(self.SPECIES_OPTIONS)
        self.species_combo.setEditable(True)
        form.addRow("物种 *:", self.species_combo)

        self.breed_input = QLineEdit()
        self.breed_input.setPlaceholderText("如：金毛、英短等")
        form.addRow("品种:", self.breed_input)

        self.gender_combo = QComboBox()
        self.gender_combo.addItems(self.GENDER_OPTIONS)
        form.addRow("性别:", self.gender_combo)

        self.birth_date = QDateEdit()
        self.birth_date.setCalendarPopup(True)
        self.birth_date.setDate(QDate.currentDate())
        self.birth_date.setDisplayFormat("yyyy-MM-dd")
        form.addRow("出生日期:", self.birth_date)

        self.weight_input = QDoubleSpinBox()
        self.weight_input.setRange(0, 500)
        self.weight_input.setDecimals(2)
        self.weight_input.setSuffix(" kg")
        form.addRow("体重:", self.weight_input)

        # 照片选择
        photo_layout = QHBoxLayout()
        self.photo_label = QLabel("未选择照片")
        self.photo_label.setStyleSheet("color: #666;")
        photo_layout.addWidget(self.photo_label)

        photo_btn = QPushButton("选择照片")
        photo_btn.clicked.connect(self._select_photo)
        photo_layout.addWidget(photo_btn)
        form.addRow("照片:", photo_layout)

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

    def _load_data(self):
        """加载宠物数据"""
        self.name_input.setText(self.pet.name or "")

        if self.pet.species:
            index = self.species_combo.findText(self.pet.species)
            if index >= 0:
                self.species_combo.setCurrentIndex(index)
            else:
                self.species_combo.setEditText(self.pet.species)

        self.breed_input.setText(self.pet.breed or "")

        if self.pet.gender:
            index = self.gender_combo.findText(self.pet.gender)
            if index >= 0:
                self.gender_combo.setCurrentIndex(index)

        if self.pet.birth_date:
            if isinstance(self.pet.birth_date, str):
                self.birth_date.setDate(
                    QDate.fromString(self.pet.birth_date, "yyyy-MM-dd")
                )
            else:
                self.birth_date.setDate(
                    QDate(
                        self.pet.birth_date.year,
                        self.pet.birth_date.month,
                        self.pet.birth_date.day,
                    )
                )

        if self.pet.weight:
            self.weight_input.setValue(self.pet.weight)

        if self.pet.photo_path:
            self.photo_label.setText(os.path.basename(self.pet.photo_path))

        self.notes_input.setPlainText(self.pet.notes or "")

    def _select_photo(self):
        """选择照片"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择照片", "", "图片文件 (*.png *.jpg *.jpeg *.bmp *.gif)"
        )

        if file_path:
            # 复制到资源目录
            resources_dir = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                "resources",
                "images",
            )
            os.makedirs(resources_dir, exist_ok=True)

            filename = os.path.basename(file_path)
            dest_path = os.path.join(resources_dir, filename)

            try:
                shutil.copy(file_path, dest_path)
                self.photo_path = dest_path
                self.photo_label.setText(filename)
            except Exception as e:
                QMessageBox.warning(self, "错误", f"复制照片失败: {e}")

    def _save(self):
        """保存"""
        name = self.name_input.text().strip()
        species = self.species_combo.currentText().strip()

        if not name:
            QMessageBox.warning(self, "提示", "请输入宠物昵称")
            return

        if not species:
            QMessageBox.warning(self, "提示", "请选择或输入物种")
            return

        self.accept()

    def get_data(self) -> dict:
        """获取表单数据"""
        birth = self.birth_date.date()
        return {
            "name": self.name_input.text().strip(),
            "species": self.species_combo.currentText().strip(),
            "breed": self.breed_input.text().strip(),
            "gender": self.gender_combo.currentText(),
            "birth_date": date(birth.year(), birth.month(), birth.day()),
            "weight": self.weight_input.value()
            if self.weight_input.value() > 0
            else None,
            "photo_path": self.photo_path,
            "notes": self.notes_input.toPlainText().strip(),
        }

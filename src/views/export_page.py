"""
数据导出页面
"""

from datetime import datetime

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QCheckBox,
    QFileDialog,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QRadioButton,
    QVBoxLayout,
    QWidget,
)

from ..models.daily_record import DailyRecord
from ..models.medical_record import MedicalRecord
from ..models.pet import Pet
from ..models.vaccine_record import VaccineRecord

# 尝试导入pandas和reportlab
try:
    import pandas as pd

    HAS_PANDAS = True
except ImportError:
    HAS_PANDAS = False

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import (
        Paragraph,
        SimpleDocTemplate,
        Spacer,
        Table,
        TableStyle,
    )

    HAS_REPORTLAB = True

    # 注册中文字体
    try:
        pdfmetrics.registerFont(TTFont("SimHei", "simhei.ttf"))
    except Exception:
        try:
            pdfmetrics.registerFont(TTFont("SimHei", "C:/Windows/Fonts/simhei.ttf"))
        except Exception:
            HAS_REPORTLAB = False
except ImportError:
    HAS_REPORTLAB = False


class ExportPage(QWidget):
    """数据导出页面"""

    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self._init_ui()

    def _init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        layout.setSpacing(20)

        # 导出范围
        scope_group = QGroupBox("导出范围")
        scope_group.setStyleSheet("""
            QGroupBox {
                background-color: white;
                border-radius: 8px;
                font-weight: bold;
                padding: 20px;
                padding-top: 30px;
            }
        """)
        scope_layout = QVBoxLayout(scope_group)

        self.scope_all = QRadioButton("导出所有宠物数据")
        self.scope_current = QRadioButton("仅导出当前选中宠物的数据")
        self.scope_current.setChecked(True)

        scope_layout.addWidget(self.scope_all)
        scope_layout.addWidget(self.scope_current)

        layout.addWidget(scope_group)

        # 导出内容
        content_group = QGroupBox("导出内容")
        content_group.setStyleSheet("""
            QGroupBox {
                background-color: white;
                border-radius: 8px;
                font-weight: bold;
                padding: 20px;
                padding-top: 30px;
            }
        """)
        content_layout = QVBoxLayout(content_group)

        self.export_pet = QCheckBox("宠物基本信息")
        self.export_pet.setChecked(True)
        content_layout.addWidget(self.export_pet)

        self.export_medical = QCheckBox("医疗记录")
        self.export_medical.setChecked(True)
        content_layout.addWidget(self.export_medical)

        self.export_vaccine = QCheckBox("疫苗/驱虫记录")
        self.export_vaccine.setChecked(True)
        content_layout.addWidget(self.export_vaccine)

        self.export_daily = QCheckBox("日常记录")
        self.export_daily.setChecked(True)
        content_layout.addWidget(self.export_daily)

        layout.addWidget(content_group)

        # 导出格式
        format_group = QGroupBox("导出格式")
        format_group.setStyleSheet("""
            QGroupBox {
                background-color: white;
                border-radius: 8px;
                font-weight: bold;
                padding: 20px;
                padding-top: 30px;
            }
        """)
        format_layout = QHBoxLayout(format_group)

        self.format_excel = QRadioButton("Excel (.xlsx)")
        self.format_excel.setChecked(True)
        self.format_excel.setEnabled(HAS_PANDAS)
        if not HAS_PANDAS:
            self.format_excel.setText("Excel (.xlsx) - 需安装pandas")
        format_layout.addWidget(self.format_excel)

        self.format_pdf = QRadioButton("PDF (.pdf)")
        self.format_pdf.setEnabled(HAS_REPORTLAB)
        if not HAS_REPORTLAB:
            self.format_pdf.setText("PDF (.pdf) - 需安装reportlab")
        format_layout.addWidget(self.format_pdf)

        format_layout.addStretch()

        layout.addWidget(format_group)

        # 导出按钮
        btn_frame = QFrame()
        btn_layout = QHBoxLayout(btn_frame)
        btn_layout.addStretch()

        export_btn = QPushButton("导出数据")
        export_btn.setMinimumWidth(150)
        export_btn.setMinimumHeight(45)
        export_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                font-size: 16px;
                font-weight: bold;
            }
        """)
        export_btn.clicked.connect(self._export)
        btn_layout.addWidget(export_btn)

        btn_layout.addStretch()

        layout.addWidget(btn_frame)

        # 进度条
        self.progress = QProgressBar()
        self.progress.setVisible(False)
        layout.addWidget(self.progress)

        # 提示
        tip = QLabel("提示: 导出的文件将保存到您选择的位置")
        tip.setStyleSheet("color: #666; font-size: 12px;")
        tip.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(tip)

        layout.addStretch()

    def refresh(self):
        """刷新"""
        pass

    def _get_export_data(self) -> dict:
        """获取要导出的数据"""
        data = {
            "pets": [],
            "medical_records": [],
            "vaccine_records": [],
            "daily_records": [],
        }

        # 获取宠物列表
        if self.scope_all.isChecked():
            pets = Pet.get_by_user(self.main_window.user.id)
        else:
            if self.main_window.current_pet:
                pets = [self.main_window.current_pet]
            else:
                pets = []

        if not pets:
            return data

        for pet in pets:
            if self.export_pet.isChecked():
                data["pets"].append(
                    {
                        "昵称": pet.name,
                        "物种": pet.species,
                        "品种": pet.breed or "",
                        "性别": pet.gender or "",
                        "出生日期": str(pet.birth_date) if pet.birth_date else "",
                        "年龄": pet.get_age(),
                        "体重(kg)": pet.weight or "",
                        "备注": pet.notes or "",
                    }
                )

            if self.export_medical.isChecked():
                records = MedicalRecord.get_by_pet(pet.id)
                for r in records:
                    data["medical_records"].append(
                        {
                            "宠物": pet.name,
                            "就诊日期": str(r.visit_date) if r.visit_date else "",
                            "医院": r.hospital or "",
                            "医生": r.doctor or "",
                            "症状": r.symptoms or "",
                            "诊断": r.diagnosis or "",
                            "治疗": r.treatment or "",
                            "用药": r.medication or "",
                            "检查结果": r.examination_results or "",
                            "费用": r.cost or "",
                            "备注": r.notes or "",
                        }
                    )

            if self.export_vaccine.isChecked():
                records = VaccineRecord.get_by_pet(pet.id)
                for r in records:
                    data["vaccine_records"].append(
                        {
                            "宠物": pet.name,
                            "类型": r.get_type_display(),
                            "名称": r.vaccine_name or "",
                            "接种日期": str(r.vaccination_date)
                            if r.vaccination_date
                            else "",
                            "下次日期": str(r.next_date) if r.next_date else "",
                            "周期(天)": r.cycle_days or "",
                            "医院": r.hospital or "",
                            "提醒": "是" if r.reminder_enabled else "否",
                            "备注": r.notes or "",
                        }
                    )

            if self.export_daily.isChecked():
                records = DailyRecord.get_by_pet(pet.id, limit=365)
                for r in records:
                    data["daily_records"].append(
                        {
                            "宠物": pet.name,
                            "日期": str(r.record_date) if r.record_date else "",
                            "食物类型": r.food_type or "",
                            "进食量(g)": r.food_amount or "",
                            "饮水量(ml)": r.water_amount or "",
                            "运动类型": r.exercise_type or "",
                            "运动时长(分)": r.exercise_duration or "",
                            "排便": "正常" if r.defecation_normal else "异常",
                            "排便备注": r.defecation_notes or "",
                            "体重(kg)": r.weight or "",
                            "心情": r.mood or "",
                            "备注": r.notes or "",
                        }
                    )

        return data

    def _export(self):
        """执行导出"""
        # 检查是否有数据
        data = self._get_export_data()

        has_data = any(
            [
                data["pets"],
                data["medical_records"],
                data["vaccine_records"],
                data["daily_records"],
            ]
        )

        if not has_data:
            QMessageBox.warning(self, "提示", "没有可导出的数据")
            return

        # 选择保存位置
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        if self.format_excel.isChecked():
            if not HAS_PANDAS:
                QMessageBox.warning(self, "错误", "未安装pandas库，无法导出Excel")
                return

            default_name = f"宠物数据_{timestamp}.xlsx"
            file_path, _ = QFileDialog.getSaveFileName(
                self, "保存Excel文件", default_name, "Excel文件 (*.xlsx)"
            )

            if file_path:
                self._export_to_excel(data, file_path)

        elif self.format_pdf.isChecked():
            if not HAS_REPORTLAB:
                QMessageBox.warning(
                    self, "错误", "未安装reportlab库或缺少中文字体，无法导出PDF"
                )
                return

            default_name = f"宠物数据_{timestamp}.pdf"
            file_path, _ = QFileDialog.getSaveFileName(
                self, "保存PDF文件", default_name, "PDF文件 (*.pdf)"
            )

            if file_path:
                self._export_to_pdf(data, file_path)

    def _export_to_excel(self, data: dict, file_path: str):
        """导出到Excel"""
        try:
            self.progress.setVisible(True)
            self.progress.setValue(0)

            with pd.ExcelWriter(file_path, engine="openpyxl") as writer:
                if data["pets"]:
                    self.progress.setValue(25)
                    df = pd.DataFrame(data["pets"])
                    df.to_excel(writer, sheet_name="宠物信息", index=False)

                if data["medical_records"]:
                    self.progress.setValue(50)
                    df = pd.DataFrame(data["medical_records"])
                    df.to_excel(writer, sheet_name="医疗记录", index=False)

                if data["vaccine_records"]:
                    self.progress.setValue(75)
                    df = pd.DataFrame(data["vaccine_records"])
                    df.to_excel(writer, sheet_name="疫苗驱虫", index=False)

                if data["daily_records"]:
                    self.progress.setValue(90)
                    df = pd.DataFrame(data["daily_records"])
                    df.to_excel(writer, sheet_name="日常记录", index=False)

            self.progress.setValue(100)
            QMessageBox.information(self, "成功", f"数据已导出到:\n{file_path}")

        except Exception as e:
            QMessageBox.warning(self, "错误", f"导出失败: {e}")
        finally:
            self.progress.setVisible(False)

    def _export_to_pdf(self, data: dict, file_path: str):
        """导出到PDF"""
        try:
            self.progress.setVisible(True)
            self.progress.setValue(0)

            doc = SimpleDocTemplate(file_path, pagesize=A4)
            elements = []

            # 样式
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                "Title",
                parent=styles["Heading1"],
                fontName="SimHei",
                fontSize=18,
                spaceAfter=20,
            )
            heading_style = ParagraphStyle(
                "Heading",
                parent=styles["Heading2"],
                fontName="SimHei",
                fontSize=14,
                spaceAfter=10,
                spaceBefore=15,
            )

            # 标题
            elements.append(Paragraph("宠物信息管理系统 - 数据导出", title_style))
            elements.append(
                Paragraph(
                    f"导出时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                    styles["Normal"],
                )
            )
            elements.append(Spacer(1, 20))

            self.progress.setValue(20)

            # 宠物信息表
            if data["pets"]:
                elements.append(Paragraph("宠物基本信息", heading_style))
                table_data = [list(data["pets"][0].keys())]
                for pet in data["pets"]:
                    table_data.append(list(pet.values()))

                table = Table(table_data)
                table.setStyle(
                    TableStyle(
                        [
                            ("FONTNAME", (0, 0), (-1, -1), "SimHei"),
                            ("FONTSIZE", (0, 0), (-1, -1), 9),
                            ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
                            ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                            ("GRID", (0, 0), (-1, -1), 1, colors.black),
                            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                        ]
                    )
                )
                elements.append(table)

            self.progress.setValue(40)

            # 医疗记录表
            if data["medical_records"]:
                elements.append(Paragraph("医疗记录", heading_style))
                # 只显示关键字段
                keys = ["宠物", "就诊日期", "医院", "诊断", "用药", "费用"]
                table_data = [keys]
                for record in data["medical_records"]:
                    table_data.append([str(record.get(k, ""))[:20] for k in keys])

                table = Table(table_data)
                table.setStyle(
                    TableStyle(
                        [
                            ("FONTNAME", (0, 0), (-1, -1), "SimHei"),
                            ("FONTSIZE", (0, 0), (-1, -1), 8),
                            ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
                            ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                            ("GRID", (0, 0), (-1, -1), 1, colors.black),
                        ]
                    )
                )
                elements.append(table)

            self.progress.setValue(60)

            # 疫苗记录表
            if data["vaccine_records"]:
                elements.append(Paragraph("疫苗/驱虫记录", heading_style))
                keys = ["宠物", "类型", "名称", "接种日期", "下次日期", "提醒"]
                table_data = [keys]
                for record in data["vaccine_records"]:
                    table_data.append([str(record.get(k, "")) for k in keys])

                table = Table(table_data)
                table.setStyle(
                    TableStyle(
                        [
                            ("FONTNAME", (0, 0), (-1, -1), "SimHei"),
                            ("FONTSIZE", (0, 0), (-1, -1), 8),
                            ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
                            ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                            ("GRID", (0, 0), (-1, -1), 1, colors.black),
                        ]
                    )
                )
                elements.append(table)

            self.progress.setValue(80)

            # 日常记录表（只显示最近30条）
            if data["daily_records"]:
                elements.append(Paragraph("日常记录（最近30条）", heading_style))
                keys = [
                    "宠物",
                    "日期",
                    "食物类型",
                    "进食量(g)",
                    "运动时长(分)",
                    "排便",
                    "心情",
                ]
                table_data = [keys]
                for record in data["daily_records"][:30]:
                    table_data.append([str(record.get(k, "")) for k in keys])

                table = Table(table_data)
                table.setStyle(
                    TableStyle(
                        [
                            ("FONTNAME", (0, 0), (-1, -1), "SimHei"),
                            ("FONTSIZE", (0, 0), (-1, -1), 8),
                            ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
                            ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                            ("GRID", (0, 0), (-1, -1), 1, colors.black),
                        ]
                    )
                )
                elements.append(table)

            self.progress.setValue(90)

            doc.build(elements)

            self.progress.setValue(100)
            QMessageBox.information(self, "成功", f"数据已导出到:\n{file_path}")

        except Exception as e:
            QMessageBox.warning(self, "错误", f"导出失败: {e}")
        finally:
            self.progress.setVisible(False)

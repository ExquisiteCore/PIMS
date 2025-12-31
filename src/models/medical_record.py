"""
医疗记录模型
"""

from datetime import date
from typing import List, Optional

from .database import Database


class MedicalRecord:
    """医疗记录类"""

    def __init__(
        self,
        id: int = None,
        pet_id: int = None,
        visit_date: date = None,
        hospital: str = None,
        doctor: str = None,
        symptoms: str = None,
        diagnosis: str = None,
        treatment: str = None,
        medication: str = None,
        examination_results: str = None,
        cost: float = None,
        notes: str = None,
    ):
        self.id = id
        self.pet_id = pet_id
        self.visit_date = visit_date
        self.hospital = hospital
        self.doctor = doctor
        self.symptoms = symptoms
        self.diagnosis = diagnosis
        self.treatment = treatment
        self.medication = medication
        self.examination_results = examination_results
        self.cost = cost
        self.notes = notes
        self.db = Database()

    @classmethod
    def get_by_id(cls, record_id: int) -> Optional["MedicalRecord"]:
        """根据ID获取记录"""
        db = Database()
        row = db.fetchone("SELECT * FROM medical_records WHERE id = ?", (record_id,))
        if row:
            return cls._from_row(row)
        return None

    @classmethod
    def get_by_pet(cls, pet_id: int) -> List["MedicalRecord"]:
        """获取宠物的所有医疗记录"""
        db = Database()
        rows = db.fetchall(
            "SELECT * FROM medical_records WHERE pet_id = ? ORDER BY visit_date DESC",
            (pet_id,),
        )
        return [cls._from_row(row) for row in rows]

    @classmethod
    def get_by_date_range(
        cls, pet_id: int, start_date: date, end_date: date
    ) -> List["MedicalRecord"]:
        """按时间范围查询记录"""
        db = Database()
        rows = db.fetchall(
            """
            SELECT * FROM medical_records
            WHERE pet_id = ? AND visit_date BETWEEN ? AND ?
            ORDER BY visit_date DESC
        """,
            (pet_id, start_date, end_date),
        )
        return [cls._from_row(row) for row in rows]

    @classmethod
    def _from_row(cls, row) -> "MedicalRecord":
        """从数据库行创建对象"""
        return cls(
            id=row["id"],
            pet_id=row["pet_id"],
            visit_date=row["visit_date"],
            hospital=row["hospital"],
            doctor=row["doctor"],
            symptoms=row["symptoms"],
            diagnosis=row["diagnosis"],
            treatment=row["treatment"],
            medication=row["medication"],
            examination_results=row["examination_results"],
            cost=row["cost"],
            notes=row["notes"],
        )

    def save(self) -> bool:
        """保存记录"""
        try:
            if self.id is None:
                cursor = self.db.execute(
                    """
                    INSERT INTO medical_records (pet_id, visit_date, hospital, doctor,
                                                 symptoms, diagnosis, treatment, medication,
                                                 examination_results, cost, notes)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                    (
                        self.pet_id,
                        self.visit_date,
                        self.hospital,
                        self.doctor,
                        self.symptoms,
                        self.diagnosis,
                        self.treatment,
                        self.medication,
                        self.examination_results,
                        self.cost,
                        self.notes,
                    ),
                )
                self.id = cursor.lastrowid
            else:
                self.db.execute(
                    """
                    UPDATE medical_records SET visit_date = ?, hospital = ?, doctor = ?,
                                               symptoms = ?, diagnosis = ?, treatment = ?,
                                               medication = ?, examination_results = ?,
                                               cost = ?, notes = ?
                    WHERE id = ?
                """,
                    (
                        self.visit_date,
                        self.hospital,
                        self.doctor,
                        self.symptoms,
                        self.diagnosis,
                        self.treatment,
                        self.medication,
                        self.examination_results,
                        self.cost,
                        self.notes,
                        self.id,
                    ),
                )
            return True
        except Exception as e:
            print(f"保存医疗记录失败: {e}")
            return False

    def delete(self) -> bool:
        """删除记录"""
        try:
            self.db.execute("DELETE FROM medical_records WHERE id = ?", (self.id,))
            return True
        except Exception as e:
            print(f"删除医疗记录失败: {e}")
            return False

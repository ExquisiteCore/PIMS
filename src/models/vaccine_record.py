"""
疫苗/驱虫记录模型
"""

from datetime import date, timedelta
from typing import List, Optional

from .database import Database


class VaccineRecord:
    """疫苗/驱虫记录类"""

    RECORD_TYPE_VACCINE = "vaccine"  # 疫苗
    RECORD_TYPE_DEWORMING = "deworming"  # 驱虫

    def __init__(
        self,
        id: int = None,
        pet_id: int = None,
        record_type: str = None,
        vaccine_name: str = None,
        vaccination_date: date = None,
        next_date: date = None,
        cycle_days: int = None,
        hospital: str = None,
        notes: str = None,
        reminder_enabled: int = 1,
    ):
        self.id = id
        self.pet_id = pet_id
        self.record_type = record_type  # vaccine 或 deworming
        self.vaccine_name = vaccine_name
        self.vaccination_date = vaccination_date
        self.next_date = next_date
        self.cycle_days = cycle_days
        self.hospital = hospital
        self.notes = notes
        self.reminder_enabled = reminder_enabled
        self.db = Database()

    @classmethod
    def get_by_id(cls, record_id: int) -> Optional["VaccineRecord"]:
        """根据ID获取记录"""
        db = Database()
        row = db.fetchone("SELECT * FROM vaccine_records WHERE id = ?", (record_id,))
        if row:
            return cls._from_row(row)
        return None

    @classmethod
    def get_by_pet(cls, pet_id: int, record_type: str = None) -> List["VaccineRecord"]:
        """获取宠物的疫苗/驱虫记录"""
        db = Database()
        if record_type:
            rows = db.fetchall(
                """
                SELECT * FROM vaccine_records
                WHERE pet_id = ? AND record_type = ?
                ORDER BY vaccination_date DESC
            """,
                (pet_id, record_type),
            )
        else:
            rows = db.fetchall(
                """
                SELECT * FROM vaccine_records WHERE pet_id = ?
                ORDER BY vaccination_date DESC
            """,
                (pet_id,),
            )
        return [cls._from_row(row) for row in rows]

    @classmethod
    def get_upcoming_reminders(cls, user_id: int, days: int = 7) -> List[dict]:
        """获取即将到期的提醒"""
        db = Database()
        today = date.today()
        end_date = today + timedelta(days=days)

        rows = db.fetchall(
            """
            SELECT v.*, p.name as pet_name, p.species as pet_species
            FROM vaccine_records v
            JOIN pets p ON v.pet_id = p.id
            WHERE p.user_id = ? AND v.reminder_enabled = 1
                  AND v.next_date BETWEEN ? AND ?
            ORDER BY v.next_date ASC
        """,
            (user_id, today, end_date),
        )

        reminders = []
        for row in rows:
            reminders.append(
                {
                    "record": cls._from_row(row),
                    "pet_name": row["pet_name"],
                    "pet_species": row["pet_species"],
                    "days_remaining": (
                        date.fromisoformat(row["next_date"]) - today
                    ).days
                    if isinstance(row["next_date"], str)
                    else (row["next_date"] - today).days,
                }
            )
        return reminders

    @classmethod
    def get_overdue_reminders(cls, user_id: int) -> List[dict]:
        """获取已过期的提醒"""
        db = Database()
        today = date.today()

        rows = db.fetchall(
            """
            SELECT v.*, p.name as pet_name, p.species as pet_species
            FROM vaccine_records v
            JOIN pets p ON v.pet_id = p.id
            WHERE p.user_id = ? AND v.reminder_enabled = 1 AND v.next_date < ?
            ORDER BY v.next_date ASC
        """,
            (user_id, today),
        )

        reminders = []
        for row in rows:
            next_date = (
                date.fromisoformat(row["next_date"])
                if isinstance(row["next_date"], str)
                else row["next_date"]
            )
            reminders.append(
                {
                    "record": cls._from_row(row),
                    "pet_name": row["pet_name"],
                    "pet_species": row["pet_species"],
                    "days_overdue": (today - next_date).days,
                }
            )
        return reminders

    @classmethod
    def _from_row(cls, row) -> "VaccineRecord":
        """从数据库行创建对象"""
        return cls(
            id=row["id"],
            pet_id=row["pet_id"],
            record_type=row["record_type"],
            vaccine_name=row["vaccine_name"],
            vaccination_date=row["vaccination_date"],
            next_date=row["next_date"],
            cycle_days=row["cycle_days"],
            hospital=row["hospital"],
            notes=row["notes"],
            reminder_enabled=row["reminder_enabled"],
        )

    def save(self) -> bool:
        """保存记录"""
        try:
            # 如果设置了周期，自动计算下次日期
            if self.cycle_days and self.vaccination_date and not self.next_date:
                vacc_date = self.vaccination_date
                if isinstance(vacc_date, str):
                    vacc_date = date.fromisoformat(vacc_date)
                self.next_date = vacc_date + timedelta(days=self.cycle_days)

            if self.id is None:
                cursor = self.db.execute(
                    """
                    INSERT INTO vaccine_records (pet_id, record_type, vaccine_name,
                                                 vaccination_date, next_date, cycle_days,
                                                 hospital, notes, reminder_enabled)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                    (
                        self.pet_id,
                        self.record_type,
                        self.vaccine_name,
                        self.vaccination_date,
                        self.next_date,
                        self.cycle_days,
                        self.hospital,
                        self.notes,
                        self.reminder_enabled,
                    ),
                )
                self.id = cursor.lastrowid
            else:
                self.db.execute(
                    """
                    UPDATE vaccine_records SET record_type = ?, vaccine_name = ?,
                                               vaccination_date = ?, next_date = ?,
                                               cycle_days = ?, hospital = ?, notes = ?,
                                               reminder_enabled = ?
                    WHERE id = ?
                """,
                    (
                        self.record_type,
                        self.vaccine_name,
                        self.vaccination_date,
                        self.next_date,
                        self.cycle_days,
                        self.hospital,
                        self.notes,
                        self.reminder_enabled,
                        self.id,
                    ),
                )
            return True
        except Exception as e:
            print(f"保存疫苗记录失败: {e}")
            return False

    def delete(self) -> bool:
        """删除记录"""
        try:
            self.db.execute("DELETE FROM vaccine_records WHERE id = ?", (self.id,))
            return True
        except Exception as e:
            print(f"删除疫苗记录失败: {e}")
            return False

    def get_type_display(self) -> str:
        """获取类型显示名称"""
        if self.record_type == self.RECORD_TYPE_VACCINE:
            return "疫苗接种"
        elif self.record_type == self.RECORD_TYPE_DEWORMING:
            return "驱虫"
        return "未知"

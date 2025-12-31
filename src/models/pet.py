"""
宠物模型
"""

from datetime import date
from typing import List, Optional

from .database import Database


class Pet:
    """宠物类"""

    def __init__(
        self,
        id: int = None,
        user_id: int = None,
        name: str = None,
        species: str = None,
        breed: str = None,
        gender: str = None,
        birth_date: date = None,
        weight: float = None,
        photo_path: str = None,
        notes: str = None,
    ):
        self.id = id
        self.user_id = user_id
        self.name = name
        self.species = species  # 物种：猫、狗等
        self.breed = breed  # 品种
        self.gender = gender  # 性别
        self.birth_date = birth_date
        self.weight = weight
        self.photo_path = photo_path
        self.notes = notes
        self.db = Database()

    @classmethod
    def get_by_id(cls, pet_id: int) -> Optional["Pet"]:
        """根据ID获取宠物"""
        db = Database()
        row = db.fetchone("SELECT * FROM pets WHERE id = ?", (pet_id,))
        if row:
            return cls._from_row(row)
        return None

    @classmethod
    def get_by_user(cls, user_id: int) -> List["Pet"]:
        """获取用户的所有宠物"""
        db = Database()
        rows = db.fetchall(
            "SELECT * FROM pets WHERE user_id = ? ORDER BY created_at DESC", (user_id,)
        )
        return [cls._from_row(row) for row in rows]

    @classmethod
    def _from_row(cls, row) -> "Pet":
        """从数据库行创建对象"""
        return cls(
            id=row["id"],
            user_id=row["user_id"],
            name=row["name"],
            species=row["species"],
            breed=row["breed"],
            gender=row["gender"],
            birth_date=row["birth_date"],
            weight=row["weight"],
            photo_path=row["photo_path"],
            notes=row["notes"],
        )

    def save(self) -> bool:
        """保存宠物信息"""
        try:
            if self.id is None:
                # 新建
                cursor = self.db.execute(
                    """
                    INSERT INTO pets (user_id, name, species, breed, gender,
                                      birth_date, weight, photo_path, notes)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                    (
                        self.user_id,
                        self.name,
                        self.species,
                        self.breed,
                        self.gender,
                        self.birth_date,
                        self.weight,
                        self.photo_path,
                        self.notes,
                    ),
                )
                self.id = cursor.lastrowid
            else:
                # 更新
                self.db.execute(
                    """
                    UPDATE pets SET name = ?, species = ?, breed = ?, gender = ?,
                                    birth_date = ?, weight = ?, photo_path = ?,
                                    notes = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """,
                    (
                        self.name,
                        self.species,
                        self.breed,
                        self.gender,
                        self.birth_date,
                        self.weight,
                        self.photo_path,
                        self.notes,
                        self.id,
                    ),
                )
            return True
        except Exception as e:
            print(f"保存宠物信息失败: {e}")
            return False

    def delete(self) -> bool:
        """删除宠物"""
        try:
            # 先删除关联的记录
            self.db.execute("DELETE FROM medical_records WHERE pet_id = ?", (self.id,))
            self.db.execute("DELETE FROM vaccine_records WHERE pet_id = ?", (self.id,))
            self.db.execute("DELETE FROM daily_records WHERE pet_id = ?", (self.id,))
            # 删除宠物
            self.db.execute("DELETE FROM pets WHERE id = ?", (self.id,))
            return True
        except Exception as e:
            print(f"删除宠物失败: {e}")
            return False

    @classmethod
    def search(cls, user_id: int, keyword: str) -> List["Pet"]:
        """搜索宠物"""
        db = Database()
        rows = db.fetchall(
            """
            SELECT * FROM pets
            WHERE user_id = ? AND (name LIKE ? OR species LIKE ? OR breed LIKE ?)
            ORDER BY created_at DESC
        """,
            (user_id, f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"),
        )
        return [cls._from_row(row) for row in rows]

    def get_age(self) -> str:
        """计算宠物年龄"""
        if not self.birth_date:
            return "未知"

        today = date.today()
        if isinstance(self.birth_date, str):
            birth = date.fromisoformat(self.birth_date)
        else:
            birth = self.birth_date

        years = today.year - birth.year
        months = today.month - birth.month

        if months < 0:
            years -= 1
            months += 12

        if years > 0:
            return f"{years}岁{months}个月" if months > 0 else f"{years}岁"
        else:
            return f"{months}个月"

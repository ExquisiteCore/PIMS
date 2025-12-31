"""
日常记录模型
"""

from datetime import date, timedelta
from typing import List, Optional

from .database import Database


class DailyRecord:
    """日常记录类"""

    MOOD_CHOICES = ["开心", "正常", "低落", "焦虑", "生病"]

    def __init__(
        self,
        id: int = None,
        pet_id: int = None,
        record_date: date = None,
        food_type: str = None,
        food_amount: float = None,
        water_amount: float = None,
        exercise_duration: int = None,
        exercise_type: str = None,
        defecation_normal: int = 1,
        defecation_notes: str = None,
        weight: float = None,
        mood: str = None,
        notes: str = None,
    ):
        self.id = id
        self.pet_id = pet_id
        self.record_date = record_date
        self.food_type = food_type
        self.food_amount = food_amount  # 克
        self.water_amount = water_amount  # 毫升
        self.exercise_duration = exercise_duration  # 分钟
        self.exercise_type = exercise_type
        self.defecation_normal = defecation_normal  # 1正常 0异常
        self.defecation_notes = defecation_notes
        self.weight = weight  # 公斤
        self.mood = mood
        self.notes = notes
        self.db = Database()

    @classmethod
    def get_by_id(cls, record_id: int) -> Optional["DailyRecord"]:
        """根据ID获取记录"""
        db = Database()
        row = db.fetchone("SELECT * FROM daily_records WHERE id = ?", (record_id,))
        if row:
            return cls._from_row(row)
        return None

    @classmethod
    def get_by_pet(cls, pet_id: int, limit: int = 30) -> List["DailyRecord"]:
        """获取宠物的日常记录"""
        db = Database()
        rows = db.fetchall(
            """
            SELECT * FROM daily_records WHERE pet_id = ?
            ORDER BY record_date DESC LIMIT ?
        """,
            (pet_id, limit),
        )
        return [cls._from_row(row) for row in rows]

    @classmethod
    def get_by_date_range(
        cls, pet_id: int, start_date: date, end_date: date
    ) -> List["DailyRecord"]:
        """按时间范围查询记录"""
        db = Database()
        rows = db.fetchall(
            """
            SELECT * FROM daily_records
            WHERE pet_id = ? AND record_date BETWEEN ? AND ?
            ORDER BY record_date DESC
        """,
            (pet_id, start_date, end_date),
        )
        return [cls._from_row(row) for row in rows]

    @classmethod
    def get_by_date(cls, pet_id: int, record_date: date) -> Optional["DailyRecord"]:
        """获取特定日期的记录"""
        db = Database()
        row = db.fetchone(
            """
            SELECT * FROM daily_records WHERE pet_id = ? AND record_date = ?
        """,
            (pet_id, record_date),
        )
        if row:
            return cls._from_row(row)
        return None

    @classmethod
    def _from_row(cls, row) -> "DailyRecord":
        """从数据库行创建对象"""
        return cls(
            id=row["id"],
            pet_id=row["pet_id"],
            record_date=row["record_date"],
            food_type=row["food_type"],
            food_amount=row["food_amount"],
            water_amount=row["water_amount"],
            exercise_duration=row["exercise_duration"],
            exercise_type=row["exercise_type"],
            defecation_normal=row["defecation_normal"],
            defecation_notes=row["defecation_notes"],
            weight=row["weight"],
            mood=row["mood"],
            notes=row["notes"],
        )

    def save(self) -> bool:
        """保存记录"""
        try:
            if self.id is None:
                cursor = self.db.execute(
                    """
                    INSERT INTO daily_records (pet_id, record_date, food_type, food_amount,
                                               water_amount, exercise_duration, exercise_type,
                                               defecation_normal, defecation_notes, weight,
                                               mood, notes)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                    (
                        self.pet_id,
                        self.record_date,
                        self.food_type,
                        self.food_amount,
                        self.water_amount,
                        self.exercise_duration,
                        self.exercise_type,
                        self.defecation_normal,
                        self.defecation_notes,
                        self.weight,
                        self.mood,
                        self.notes,
                    ),
                )
                self.id = cursor.lastrowid
            else:
                self.db.execute(
                    """
                    UPDATE daily_records SET record_date = ?, food_type = ?, food_amount = ?,
                                             water_amount = ?, exercise_duration = ?,
                                             exercise_type = ?, defecation_normal = ?,
                                             defecation_notes = ?, weight = ?, mood = ?, notes = ?
                    WHERE id = ?
                """,
                    (
                        self.record_date,
                        self.food_type,
                        self.food_amount,
                        self.water_amount,
                        self.exercise_duration,
                        self.exercise_type,
                        self.defecation_normal,
                        self.defecation_notes,
                        self.weight,
                        self.mood,
                        self.notes,
                        self.id,
                    ),
                )
            return True
        except Exception as e:
            print(f"保存日常记录失败: {e}")
            return False

    def delete(self) -> bool:
        """删除记录"""
        try:
            self.db.execute("DELETE FROM daily_records WHERE id = ?", (self.id,))
            return True
        except Exception as e:
            print(f"删除日常记录失败: {e}")
            return False

    @classmethod
    def get_health_analysis(cls, pet_id: int, days: int = 30) -> dict:
        """生成健康状态分析"""
        end_date = date.today()
        start_date = end_date - timedelta(days=days)

        records = cls.get_by_date_range(pet_id, start_date, end_date)

        if not records:
            return {"has_data": False, "message": "暂无日常记录数据"}

        # 统计分析
        total_records = len(records)

        # 体重变化
        weights = [r.weight for r in records if r.weight]
        weight_trend = None
        if len(weights) >= 2:
            weight_trend = weights[0] - weights[-1]  # 最新 - 最早

        # 平均运动时长
        exercise_times = [r.exercise_duration for r in records if r.exercise_duration]
        avg_exercise = (
            sum(exercise_times) / len(exercise_times) if exercise_times else 0
        )

        # 排便情况
        defecation_records = [r for r in records if r.defecation_normal is not None]
        abnormal_count = sum(1 for r in defecation_records if r.defecation_normal == 0)

        # 心情分布
        mood_dist = {}
        for r in records:
            if r.mood:
                mood_dist[r.mood] = mood_dist.get(r.mood, 0) + 1

        # 平均饮食
        food_amounts = [r.food_amount for r in records if r.food_amount]
        avg_food = sum(food_amounts) / len(food_amounts) if food_amounts else 0

        water_amounts = [r.water_amount for r in records if r.water_amount]
        avg_water = sum(water_amounts) / len(water_amounts) if water_amounts else 0

        return {
            "has_data": True,
            "period_days": days,
            "total_records": total_records,
            "weight_trend": weight_trend,
            "current_weight": weights[0] if weights else None,
            "avg_exercise_minutes": round(avg_exercise, 1),
            "abnormal_defecation_count": abnormal_count,
            "mood_distribution": mood_dist,
            "avg_food_grams": round(avg_food, 1),
            "avg_water_ml": round(avg_water, 1),
            "weights": weights,
            "dates": [r.record_date for r in records],
        }

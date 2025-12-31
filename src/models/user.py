"""
用户模型
"""

from typing import Optional

from .database import Database


class User:
    """用户类"""

    def __init__(self, id: int = None, username: str = None, password: str = None):
        self.id = id
        self.username = username
        self.password = password
        self.db = Database()

    @classmethod
    def authenticate(cls, username: str, password: str) -> Optional["User"]:
        """用户认证"""
        db = Database()
        row = db.fetchone(
            "SELECT * FROM users WHERE username = ? AND password = ?",
            (username, password),
        )
        if row:
            return cls(id=row["id"], username=row["username"], password=row["password"])
        return None

    @classmethod
    def get_by_id(cls, user_id: int) -> Optional["User"]:
        """根据ID获取用户"""
        db = Database()
        row = db.fetchone("SELECT * FROM users WHERE id = ?", (user_id,))
        if row:
            return cls(id=row["id"], username=row["username"], password=row["password"])
        return None

    @classmethod
    def get_by_username(cls, username: str) -> Optional["User"]:
        """根据用户名获取用户"""
        db = Database()
        row = db.fetchone("SELECT * FROM users WHERE username = ?", (username,))
        if row:
            return cls(id=row["id"], username=row["username"], password=row["password"])
        return None

    @classmethod
    def create(cls, username: str, password: str) -> Optional["User"]:
        """创建新用户"""
        db = Database()
        try:
            cursor = db.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, password),
            )
            return cls(id=cursor.lastrowid, username=username, password=password)
        except Exception:
            return None

    def update_password(self, new_password: str) -> bool:
        """更新密码"""
        try:
            self.db.execute(
                "UPDATE users SET password = ? WHERE id = ?", (new_password, self.id)
            )
            self.password = new_password
            return True
        except Exception:
            return False

    def delete(self) -> bool:
        """删除用户"""
        try:
            self.db.execute("DELETE FROM users WHERE id = ?", (self.id,))
            return True
        except Exception:
            return False

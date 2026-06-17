from storage.db import db
from typing import Optional, Dict
from datetime import datetime


class UserRepository:
    """用户数据访问"""

    def __init__(self):
        self.conn = db.get_connection()

    def get_or_create(self, username: str = "demo_user") -> Dict:
        """获取或创建用户"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        row = cursor.fetchone()
        if row:
            return dict(row)
        cursor.execute(
            "INSERT INTO users (username, streak) VALUES (?, 0)",
            (username,),
        )
        self.conn.commit()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        return dict(cursor.fetchone())

    def get_user(self, user_id: int) -> Optional[Dict]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def update_streak(self, user_id: int, streak: int):
        cursor = self.conn.cursor()
        cursor.execute(
            "UPDATE users SET streak = ?, last_login = ? WHERE id = ?",
            (streak, datetime.now(), user_id),
        )
        self.conn.commit()


user_repo = UserRepository()

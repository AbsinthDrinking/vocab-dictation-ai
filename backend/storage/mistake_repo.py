from storage.db import db
from typing import List, Dict
from datetime import datetime


class MistakeRepository:
    """错词数据访问"""

    def __init__(self):
        self.conn = db.get_connection()

    def record(self, user_id: int, word_text: str):
        """记录一次错误（存在则 +1，否则新增）"""
        cursor = self.conn.cursor()
        cursor.execute(
            """INSERT INTO mistakes (user_id, word_text, wrong_count, last_wrong)
               VALUES (?, ?, 1, ?)
               ON CONFLICT(user_id, word_text) DO UPDATE SET
               wrong_count = wrong_count + 1,
               last_wrong = excluded.last_wrong""",
            (user_id, word_text, datetime.now()),
        )
        self.conn.commit()

    def get_user_mistakes(self, user_id: int) -> List[Dict]:
        """获取用户所有错词"""
        cursor = self.conn.cursor()
        cursor.execute(
            """SELECT m.user_id, m.word_text, m.wrong_count, m.last_wrong,
                      w.meaning, w.difficulty, w.tags
               FROM mistakes m
               JOIN words w ON m.word_text = w.text
               WHERE m.user_id = ?
               ORDER BY m.wrong_count DESC""",
            (user_id,),
        )
        return [dict(row) for row in cursor.fetchall()]

    def get_mistake_count(self, user_id: int) -> int:
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT COUNT(*) as cnt FROM mistakes WHERE user_id = ?",
            (user_id,),
        )
        return cursor.fetchone()["cnt"]

    def remove(self, user_id: int, word_text: str):
        """标记已掌握，从错词本移除"""
        cursor = self.conn.cursor()
        cursor.execute(
            "DELETE FROM mistakes WHERE user_id = ? AND word_text = ?",
            (user_id, word_text),
        )
        self.conn.commit()


mistake_repo = MistakeRepository()

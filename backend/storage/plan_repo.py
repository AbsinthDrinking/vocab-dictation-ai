from storage.db import db
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import json


class PlanRepository:
    """学习计划数据访问"""

    def __init__(self):
        self.conn = db.get_connection()

    def create_plan(
        self,
        user_id: int,
        word_texts: List[str],
        scheduled_at: datetime = None,
    ) -> int:
        """创建学习计划"""
        if scheduled_at is None:
            scheduled_at = datetime.now() + timedelta(days=1)
        cursor = self.conn.cursor()
        cursor.execute(
            """INSERT OR REPLACE INTO plans (user_id, word_texts, scheduled_at, completed)
               VALUES (?, ?, ?, 0)""",
            (user_id, json.dumps(word_texts), scheduled_at),
        )
        self.conn.commit()
        return cursor.lastrowid

    def get_user_plans(self, user_id: int) -> List[Dict]:
        """获取用户学习计划"""
        cursor = self.conn.cursor()
        cursor.execute(
            """SELECT * FROM plans WHERE user_id = ?
               ORDER BY scheduled_at DESC LIMIT 30""",
            (user_id,),
        )
        results = []
        for row in cursor.fetchall():
            d = dict(row)
            d["word_texts"] = json.loads(d["word_texts"])
            results.append(d)
        return results

    def mark_completed(self, user_id: int, scheduled_at: str):
        cursor = self.conn.cursor()
        cursor.execute(
            """UPDATE plans SET completed = 1
               WHERE user_id = ? AND scheduled_at = ?""",
            (user_id, scheduled_at),
        )
        self.conn.commit()

    def get_today_plan(self, user_id: int) -> Optional[Dict]:
        today = datetime.now().strftime("%Y-%m-%d")
        cursor = self.conn.cursor()
        cursor.execute(
            """SELECT * FROM plans WHERE user_id = ? AND date(scheduled_at) = ?
               ORDER BY scheduled_at DESC LIMIT 1""",
            (user_id, today),
        )
        row = cursor.fetchone()
        if row:
            d = dict(row)
            d["word_texts"] = json.loads(d["word_texts"])
            return d
        return None


plan_repo = PlanRepository()

from storage.db import db
from typing import List, Dict, Optional
from datetime import datetime, timedelta


class MasteryRepository:
    """掌握度数据访问"""

    def __init__(self):
        self.conn = db.get_connection()

    def upsert(self, user_id: int, word_text: str, score: float):
        """更新掌握度评分"""
        now = datetime.now()
        # 根据分数决定下次复习时间
        if score >= 0.9:
            next_review = now + timedelta(days=7)
        elif score >= 0.7:
            next_review = now + timedelta(days=3)
        elif score >= 0.4:
            next_review = now + timedelta(days=1)
        else:
            next_review = now  # 立即需要复习

        cursor = self.conn.cursor()
        cursor.execute(
            """INSERT INTO mastery (user_id, word_text, score, next_review, last_review)
               VALUES (?, ?, ?, ?, ?)
               ON CONFLICT(user_id, word_text) DO UPDATE SET
               score = excluded.score,
               next_review = excluded.next_review,
               last_review = excluded.last_review""",
            (user_id, word_text, score, next_review, now),
        )
        self.conn.commit()

    def get_user_mastery(self, user_id: int) -> List[Dict]:
        """获取用户所有单词掌握度"""
        cursor = self.conn.cursor()
        cursor.execute(
            """SELECT m.user_id, m.word_text, m.score, m.next_review, m.last_review,
                      w.meaning, w.difficulty
               FROM mastery m
               JOIN words w ON m.word_text = w.text
               WHERE m.user_id = ?
               ORDER BY m.score ASC""",
            (user_id,),
        )
        return [dict(row) for row in cursor.fetchall()]

    def get_words_due_for_review(self, user_id: int) -> List[Dict]:
        """获取到期需要复习的单词"""
        cursor = self.conn.cursor()
        cursor.execute(
            """SELECT m.word_text, m.score,
                      w.meaning, w.difficulty, w.tags
               FROM mastery m
               JOIN words w ON m.word_text = w.text
               WHERE m.user_id = ? AND m.next_review <= ?
               ORDER BY m.score ASC""",
            (user_id, datetime.now()),
        )
        return [dict(row) for row in cursor.fetchall()]

    def get_mastery_stats(self, user_id: int) -> Dict:
        """掌握度统计"""
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT COUNT(*) as total, AVG(score) as avg_score FROM mastery WHERE user_id = ?",
            (user_id,),
        )
        row = cursor.fetchone()
        total = row["total"] or 0
        avg = round(row["avg_score"] * 100, 1) if row["avg_score"] else 0.0
        return {"total_mastered_words": total, "average_score": avg}


mastery_repo = MasteryRepository()

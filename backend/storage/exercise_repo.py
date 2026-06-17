from storage.db import db
from typing import List, Dict, Optional
from datetime import datetime, timedelta


class ExerciseRepository:
    """练习记录数据访问"""

    def __init__(self):
        self.conn = db.get_connection()

    def record(
        self,
        user_id: int,
        word_text: str,
        answer: str,
        correct: bool,
        direction: str = "en2zh",
        time_taken: int = 0,
    ) -> int:
        """记录一次练习"""
        cursor = self.conn.cursor()
        cursor.execute(
            """INSERT INTO exercises (user_id, word_text, answer, direction, correct, time_taken)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (user_id, word_text, answer, direction, correct, time_taken),
        )
        self.conn.commit()
        return cursor.lastrowid

    def get_user_exercises(
        self, user_id: int, skip: int = 0, limit: int = 50
    ) -> List[Dict]:
        cursor = self.conn.cursor()
        cursor.execute(
            """SELECT * FROM exercises WHERE user_id = ?
               ORDER BY timestamp DESC LIMIT ? OFFSET ?""",
            (user_id, limit, skip),
        )
        return [dict(row) for row in cursor.fetchall()]

    def get_overview(self, user_id: int) -> Dict:
        """统计概览"""
        cursor = self.conn.cursor()
        # 全部
        cursor.execute(
            """SELECT COUNT(*) as total, SUM(CASE WHEN correct THEN 1 ELSE 0 END) as correct
               FROM exercises WHERE user_id = ?""",
            (user_id,),
        )
        all_row = cursor.fetchone()
        total = all_row["total"] or 0
        correct = all_row["correct"] or 0

        # 今日
        today = datetime.now().strftime("%Y-%m-%d")
        cursor.execute(
            """SELECT COUNT(*) as total, SUM(CASE WHEN correct THEN 1 ELSE 0 END) as correct
               FROM exercises WHERE user_id = ? AND date(timestamp) = ?""",
            (user_id, today),
        )
        today_row = cursor.fetchone()

        return {
            "total_attempts": total,
            "correct_count": correct,
            "accuracy": round(correct / total * 100, 1) if total > 0 else 0.0,
            "today_attempts": today_row["total"] or 0,
            "today_correct": today_row["correct"] or 0,
        }

    def get_trend(self, user_id: int, days: int = 7) -> List[Dict]:
        """最近 N 天每日统计"""
        cursor = self.conn.cursor()
        result = []
        for i in range(days - 1, -1, -1):
            date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
            cursor.execute(
                """SELECT COUNT(*) as total, SUM(CASE WHEN correct THEN 1 ELSE 0 END) as correct
                   FROM exercises WHERE user_id = ? AND date(timestamp) = ?""",
                (user_id, date),
            )
            row = cursor.fetchone()
            result.append({
                "date": date,
                "total": row["total"] or 0,
                "correct": row["correct"] or 0,
            })
        return result

    def get_word_stats(self, user_id: int, word_text: str) -> Dict:
        """单个单词的练习统计"""
        cursor = self.conn.cursor()
        cursor.execute(
            """SELECT COUNT(*) as attempts,
                      SUM(CASE WHEN correct THEN 1 ELSE 0 END) as correct
               FROM exercises WHERE user_id = ? AND word_text = ?""",
            (user_id, word_text),
        )
        row = cursor.fetchone()
        total = row["attempts"] or 0
        correct = row["correct"] or 0
        return {
            "word_text": word_text,
            "attempts": total,
            "correct": correct,
            "accuracy": round(correct / total * 100, 1) if total > 0 else 0.0,
        }


exercise_repo = ExerciseRepository()

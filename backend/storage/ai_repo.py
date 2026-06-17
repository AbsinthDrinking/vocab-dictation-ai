from storage.db import db
from typing import List, Dict, Optional
import json


class AIRepository:
    """AI 日志数据访问"""

    def __init__(self):
        self.conn = db.get_connection()

    def log(
        self,
        user_id: int,
        word_text: str,
        log_type: str,
        content: Dict,
    ) -> int:
        """记录 AI 调用日志"""
        cursor = self.conn.cursor()
        cursor.execute(
            """INSERT INTO ai_logs (user_id, word_text, type, content)
               VALUES (?, ?, ?, ?)""",
            (user_id, word_text, log_type, json.dumps(content, ensure_ascii=False)),
        )
        self.conn.commit()
        return cursor.lastrowid

    def get_user_logs(
        self, user_id: int, log_type: Optional[str] = None, limit: int = 50
    ) -> List[Dict]:
        """查询 AI 日志"""
        cursor = self.conn.cursor()
        if log_type:
            cursor.execute(
                """SELECT * FROM ai_logs WHERE user_id = ? AND type = ?
                   ORDER BY created_at DESC LIMIT ?""",
                (user_id, log_type, limit),
            )
        else:
            cursor.execute(
                """SELECT * FROM ai_logs WHERE user_id = ?
                   ORDER BY created_at DESC LIMIT ?""",
                (user_id, limit),
            )
        results = []
        for row in cursor.fetchall():
            d = dict(row)
            if d["content"]:
                try:
                    d["content"] = json.loads(d["content"])
                except json.JSONDecodeError:
                    pass
            results.append(d)
        return results


ai_repo = AIRepository()

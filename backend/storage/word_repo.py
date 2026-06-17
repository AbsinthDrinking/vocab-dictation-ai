from storage.db import db
from typing import List, Optional, Dict
import sqlite3
import os


class WordRepository:
    """单词数据访问"""

    def __init__(self):
        self.conn = db.get_connection()

    def add_word(
        self,
        text: str,
        meaning: str,
        difficulty: int = 1,
        tags: str = None,
        example: str = None,
    ) -> Optional[str]:
        """添加单词，返回 text 或 None"""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                """INSERT INTO words (text, meaning, difficulty, tags, example)
                   VALUES (?, ?, ?, ?, ?)""",
                (text, meaning, difficulty, tags, example),
            )
            self.conn.commit()
            return text
        except sqlite3.IntegrityError:
            return None

    def get_word(self, text: str) -> Optional[Dict]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM words WHERE text = ?", (text,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_all_words(self, skip: int = 0, limit: int = 20) -> List[Dict]:
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT * FROM words ORDER BY created_at DESC LIMIT ? OFFSET ?",
            (limit, skip),
        )
        return [dict(row) for row in cursor.fetchall()]

    def get_total_count(self) -> int:
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) as cnt FROM words")
        return cursor.fetchone()["cnt"]

    def search_words(self, keyword: str, limit: int = 50) -> List[Dict]:
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT * FROM words WHERE text LIKE ? OR meaning LIKE ? LIMIT ?",
            (f"%{keyword}%", f"%{keyword}%", limit),
        )
        return [dict(row) for row in cursor.fetchall()]

    def import_from_file(self, file_path: str) -> int:
        """从文件批量导入单词（支持 txt/csv）"""
        if not os.path.exists(file_path):
            return -1

        count = 0
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split("\t") if "\t" in line else line.split(",")
                if len(parts) >= 2:
                    eng, chn = parts[0].strip(), parts[1].strip()
                    if self.add_word(eng, chn):
                        count += 1
        self.conn.commit()
        return count


word_repo = WordRepository()

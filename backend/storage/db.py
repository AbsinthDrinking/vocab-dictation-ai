import sqlite3
import os

DATABASE_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
DATABASE_PATH = os.path.join(DATABASE_DIR, "vocab.db")

class Database:
    """SQLite 数据库连接管理（单例）"""

    _instance = None
    _connection = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Database, cls).__new__(cls)
        return cls._instance

    def connect(self):
        """连接数据库"""
        if self._connection is None:
            os.makedirs(DATABASE_DIR, exist_ok=True)
            self._connection = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
            self._connection.row_factory = sqlite3.Row
            self._connection.execute("PRAGMA journal_mode=WAL")
            self._connection.execute("PRAGMA foreign_keys=ON")
        return self._connection

    def get_connection(self):
        """获取连接"""
        if self._connection is None:
            self.connect()
        return self._connection

    def close(self):
        """关闭连接"""
        if self._connection:
            self._connection.close()
            self._connection = None

    def init_db(self):
        """初始化数据库：建表 + 默认用户"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # 用户表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                streak INTEGER DEFAULT 0,
                last_login DATETIME,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 词库表（text 为主键，与 database/database.py 一致）
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS words (
                text TEXT PRIMARY KEY,
                meaning TEXT NOT NULL,
                difficulty INTEGER DEFAULT 1,
                tags TEXT,
                example TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 练习记录表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS exercises (
                user_id INTEGER NOT NULL,
                word_text TEXT NOT NULL,
                answer TEXT,
                direction TEXT DEFAULT 'en2zh',
                correct BOOLEAN NOT NULL,
                time_taken INTEGER,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (word_text) REFERENCES words(text)
            )
        """)

        # 错词表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS mistakes (
                user_id INTEGER NOT NULL,
                word_text TEXT NOT NULL,
                wrong_count INTEGER DEFAULT 1,
                last_wrong DATETIME DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (user_id, word_text),
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (word_text) REFERENCES words(text)
            )
        """)

        # 掌握度表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS mastery (
                user_id INTEGER NOT NULL,
                word_text TEXT NOT NULL,
                score REAL DEFAULT 0.0,
                next_review DATETIME,
                last_review DATETIME,
                PRIMARY KEY (user_id, word_text),
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (word_text) REFERENCES words(text)
            )
        """)

        # 学习计划表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS plans (
                user_id INTEGER NOT NULL,
                word_texts TEXT NOT NULL,
                scheduled_at DATETIME NOT NULL,
                completed BOOLEAN DEFAULT 0,
                PRIMARY KEY (user_id, scheduled_at),
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        # AI 日志表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ai_logs (
                user_id INTEGER NOT NULL,
                word_text TEXT NOT NULL,
                type TEXT NOT NULL,
                content TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (word_text) REFERENCES words(text)
            )
        """)

        # 确保有默认用户
        cursor.execute("""
            INSERT OR IGNORE INTO users (id, username, streak)
            VALUES (1, 'demo_user', 0)
        """)

        conn.commit()

    def seed_words(self, file_path: str):
        """从 words.txt 导入种子词库（仅当 words 表为空时）"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) as cnt FROM words")
        if cursor.fetchone()["cnt"] > 0:
            return 0

        if not os.path.exists(file_path):
            return 0

        count = 0
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split("\t")
                if len(parts) >= 2:
                    eng, chn = parts[0].strip(), parts[1].strip()
                    cursor.execute(
                        "INSERT OR IGNORE INTO words (text, meaning) VALUES (?, ?)",
                        (eng, chn),
                    )
                    count += cursor.rowcount
        conn.commit()
        return count


# 全局单例
db = Database()

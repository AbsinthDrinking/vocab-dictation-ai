# 建库文件
import sqlite3
from datetime import datetime, timedelta
import json

# 连接 SQLite 数据库
conn = sqlite3.connect("vocab.db")
cursor = conn.cursor()

# ===============================
# 1️⃣ 创建表
# ===============================

# 用户表
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    streak INTEGER DEFAULT 0,
    last_login DATETIME,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
""")

# 词库表
cursor.execute("""
CREATE TABLE IF NOT EXISTS words (
    text TEXT PRIMARY KEY,
    meaning TEXT NOT NULL,
    difficulty INTEGER DEFAULT 1,
    tags TEXT,
    example TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
""")

# 练习记录表
cursor.execute("""
CREATE TABLE IF NOT EXISTS exercises (
    user_id INTEGER NOT NULL,
    word_text TEXT NOT NULL,
    answer TEXT,
    correct BOOLEAN NOT NULL,
    time_taken INTEGER,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, word_text, timestamp),
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (word_text) REFERENCES words(text)
);
""")

# 错词表
cursor.execute("""
CREATE TABLE IF NOT EXISTS mistakes (
    user_id INTEGER NOT NULL,
    word_text TEXT NOT NULL,
    wrong_count INTEGER DEFAULT 0,
    last_wrong DATETIME,
    PRIMARY KEY (user_id, word_text),
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (word_text) REFERENCES words(text)
);
""")

# 掌握度表
cursor.execute("""
CREATE TABLE IF NOT EXISTS mastery (
    user_id INTEGER NOT NULL,
    word_text TEXT NOT NULL,
    score REAL DEFAULT 0,
    next_review DATETIME,
    last_review DATETIME,
    PRIMARY KEY (user_id, word_text),
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (word_text) REFERENCES words(text)
);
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
);
""")

# AI日志表
cursor.execute("""
CREATE TABLE IF NOT EXISTS ai_logs (
    user_id INTEGER NOT NULL,
    word_text TEXT NOT NULL,
    type TEXT NOT NULL,
    content TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, word_text, type, created_at),
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (word_text) REFERENCES words(text)
);
""")

conn.commit()

# ===============================
# 2️⃣ 初始化演示数据
# ===============================

# 示例用户
cursor.execute("INSERT OR IGNORE INTO users (username, streak, last_login) VALUES (?, ?, ?)",
               ("demo_user", 3, datetime.now()))

# 获取 demo_user 的 id
cursor.execute("SELECT id FROM users WHERE username=?", ("demo_user",))
user_id = cursor.fetchone()[0]

# 示例词库
words = [
    ("abandon", "放弃", 3, json.dumps(["verb"]), "He abandoned the project."),
    ("benevolent", "仁慈的", 4, json.dumps(["adj"]), "She had a benevolent smile."),
    ("candid", "坦率的", 2, json.dumps(["adj"]), "He gave a candid answer."),
]

for w in words:
    cursor.execute("""
    INSERT OR IGNORE INTO words (text, meaning, difficulty, tags, example)
    VALUES (?, ?, ?, ?, ?)""", w)

# 示例练习记录
exercise_records = [
    (user_id, "abandon", "放弃", True, 12, datetime.now() - timedelta(days=1)),
    (user_id, "benevolent", "好心的", False, 20, datetime.now() - timedelta(days=1)),
]

for rec in exercise_records:
    cursor.execute("""
    INSERT OR IGNORE INTO exercises (user_id, word_text, answer, correct, time_taken, timestamp)
    VALUES (?, ?, ?, ?, ?, ?)""", rec)

# 错词记录
mistakes_records = [
    (user_id, "benevolent", 1, datetime.now() - timedelta(days=1)),
]

for rec in mistakes_records:
    cursor.execute("""
    INSERT OR IGNORE INTO mistakes (user_id, word_text, wrong_count, last_wrong)
    VALUES (?, ?, ?, ?)""", rec)

# 掌握度记录
mastery_records = [
    (user_id, "abandon", 0.8, datetime.now() + timedelta(days=2), datetime.now() - timedelta(days=1)),
    (user_id, "benevolent", 0.4, datetime.now() + timedelta(days=1), datetime.now() - timedelta(days=1)),
]

for rec in mastery_records:
    cursor.execute("""
    INSERT OR IGNORE INTO mastery (user_id, word_text, score, next_review, last_review)
    VALUES (?, ?, ?, ?, ?)""", rec)

# 学习计划记录
plans_records = [
    (user_id, json.dumps(["abandon", "benevolent"]), datetime.now(), False)
]

for rec in plans_records:
    cursor.execute("""
    INSERT OR IGNORE INTO plans (user_id, word_texts, scheduled_at, completed)
    VALUES (?, ?, ?, ?)""", rec)

# AI日志记录
ai_logs_records = [
    (user_id, "abandon", "analysis", json.dumps({"tip": "注意拼写"}), datetime.now())
]

for rec in ai_logs_records:
    cursor.execute("""
    INSERT OR IGNORE INTO ai_logs (user_id, word_text, type, content, created_at)
    VALUES (?, ?, ?, ?, ?)""", rec)

conn.commit()
conn.close()

print("✅ 数据库初始化完成，演示数据已插入！")
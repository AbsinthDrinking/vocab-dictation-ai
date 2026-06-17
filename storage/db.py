# core/db.py
import sqlite3
import os

# 数据库文件路径
DB_FILE = "data/vocab.db"

def get_conn():
    """获取数据库连接"""
    os.makedirs(os.path.dirname(DB_FILE), exist_ok=True)
    return sqlite3.connect(DB_FILE)

def init_db():
    """初始化数据库，只建表一次"""
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS words (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        eng TEXT UNIQUE,
        chn TEXT,
        correct INTEGER DEFAULT 0,
        wrong INTEGER DEFAULT 0,
        last_seen REAL DEFAULT 0
    )
    """)
    conn.commit()
    conn.close()
    print("✅ 数据库表已初始化")

def load_words():
    """从数据库加载所有单词"""
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT eng, chn, correct, wrong, last_seen FROM words")
    rows = c.fetchall()
    conn.close()
    return [
        {"eng": r[0], "chn": r[1], "correct": r[2], "wrong": r[3], "last_seen": r[4]}
        for r in rows
    ]

def import_words(file_path):
    """
    导入单词文件，格式：英文\t中文
    已存在的单词会忽略
    """
    if not os.path.exists(file_path):
        print(f"❌ 文件不存在: {file_path}")
        return

    conn = get_conn()
    c = conn.cursor()
    new_count = 0

    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or "\t" not in line:
                continue
            eng, chn = line.split("\t", 1)
            try:
                c.execute(
                    "INSERT OR IGNORE INTO words (eng, chn) VALUES (?, ?)",
                    (eng, chn)
                )
                if c.rowcount > 0:
                    new_count += 1
            except Exception as e:
                print(f"插入失败: {line}, {e}")

    conn.commit()
    conn.close()
    print(f"✅ 已导入 {new_count} 条新单词")

def update_word_stats(eng, correct_inc=0, wrong_inc=0, last_seen=None):
    """更新单词练习统计"""
    if last_seen is None:
        last_seen = 0
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
    UPDATE words
    SET correct = correct + ?,
        wrong = wrong + ?,
        last_seen = ?
    WHERE eng = ?
    """, (correct_inc, wrong_inc, last_seen, eng))
    conn.commit()
    conn.close()
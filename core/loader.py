# core/loader.py
import sqlite3
from storage.db import get_conn as get_connection  # SQLite 连接
WORDS_TABLE = "words"
DATA_TABLE = "data"

def load_words(file_path):
    """
    从文本文件读取单词表，格式：英文\t中文
    """
    words = []
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip() and "\t" in line:
                eng, chn = line.strip().split("\t", 1)
                words.append({"eng": eng, "chn": chn})
    return words

def init_db(words):
    """
    初始化数据库表和单词记录
    """
    conn = get_connection()
    cursor = conn.cursor()

    # 创建表
    cursor.execute(f"""
    CREATE TABLE IF NOT EXISTS {WORDS_TABLE} (
        eng TEXT PRIMARY KEY,
        chn TEXT NOT NULL
    )
    """)
    cursor.execute(f"""
    CREATE TABLE IF NOT EXISTS {DATA_TABLE} (
        eng TEXT PRIMARY KEY,
        correct INTEGER DEFAULT 0,
        wrong INTEGER DEFAULT 0,
        last_seen REAL DEFAULT 0,
        FOREIGN KEY (eng) REFERENCES {WORDS_TABLE}(eng)
    )
    """)

    # 插入单词表（如果不存在）
    for w in words:
        cursor.execute(f"""
        INSERT OR IGNORE INTO {WORDS_TABLE} (eng, chn)
        VALUES (?, ?)
        """, (w["eng"], w["chn"]))

        # 初始化 data 表
        cursor.execute(f"""
        INSERT OR IGNORE INTO {DATA_TABLE} (eng, correct, wrong, last_seen)
        VALUES (?, 0, 0, 0)
        """, (w["eng"],))

    conn.commit()
    conn.close()

def load_data(words=None):
    """
    加载学习数据，返回字典形式，格式与 JSON 版一致
    """
    conn = get_connection()
    cursor = conn.cursor()

    # 如果 words 提供了，则初始化数据库
    if words:
        init_db(words)

    cursor.execute(f"SELECT eng, correct, wrong, last_seen FROM {DATA_TABLE}")
    rows = cursor.fetchall()
    conn.close()

    data = {}
    for eng, correct, wrong, last_seen in rows:
        data[eng] = {"correct": correct, "wrong": wrong, "last_seen": last_seen}
    return data

def save_data(data):
    """
    保存学习数据到数据库
    """
    conn = get_connection()
    cursor = conn.cursor()

    for eng, info in data.items():
        cursor.execute(f"""
        UPDATE {DATA_TABLE}
        SET correct = ?, wrong = ?, last_seen = ?
        WHERE eng = ?
        """, (info["correct"], info["wrong"], info["last_seen"], eng))

    conn.commit()
    conn.close()
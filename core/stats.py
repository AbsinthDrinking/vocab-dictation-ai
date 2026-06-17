# core/stats.py
from storage.db import get_conn as get_connection

def show_stats():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT SUM(correct + wrong) FROM words")
    total = cursor.fetchone()[0] or 0

    cursor.execute("SELECT SUM(correct) FROM words")
    correct = cursor.fetchone()[0] or 0

    print("\n📊 总体统计")
    print("-" * 20)
    print(f"总练习次数：{total}")
    if total > 0:
        print(f"正确率：{correct/total:.2%}")

    conn.close()


def show_wrong_words():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT eng, wrong FROM words WHERE wrong > 0")
    wrong_words = cursor.fetchall()

    print("\n📚 错词本")
    print("-" * 20)
    if not wrong_words:
        print("暂无错词")
        return

    for eng, wrong in wrong_words:
        print(f"{eng}（错 {wrong} 次）")

    conn.close()
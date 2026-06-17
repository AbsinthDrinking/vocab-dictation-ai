# cli/menu.py
from storage.db import init_db, load_words, import_words, update_word_stats
import time
import random

def calc_weight(info):
    now = time.time()
    return info["wrong"] * 2 + (now - info["last_seen"]) * 0.0001 - info["correct"] * 0.5

def pick_word(words, last_word=None, only_wrong=False):
    candidates = words
    if only_wrong:
        candidates = [w for w in words if w["wrong"] > 0]
        if not candidates:
            print("暂无错词，本次使用全量词库")
            candidates = words

    if last_word in candidates and len(candidates) > 1:
        candidates = [w for w in candidates if w != last_word]

    weights = [max(0.1, calc_weight(w)) for w in candidates]
    return random.choices(candidates, weights=weights, k=1)[0]

def translation_mode(direction="eng2chn", only_wrong=False):
    words = load_words()
    total = 0
    correct_count = 0
    last_word = None

    print("\n🎯 开始翻译练习（输入 q 退出）")

    while True:
        word = pick_word(words, last_word, only_wrong)
        last_word = word

        if direction == "eng2chn":
            prompt = f"翻译成中文: {word['eng']}\n答案（q退出）："
            correct_answer = word["chn"]
        else:
            prompt = f"翻译成英文: {word['chn']}\n答案（q退出）："
            correct_answer = word["eng"]

        user_input = input(prompt).strip()
        if user_input.lower() == "q":
            break

        total += 1
        if user_input.lower() == correct_answer.lower():
            print("✅ 正确")
            correct_count += 1
            update_word_stats(word["eng"], correct_inc=1, last_seen=time.time())
        else:
            print(f"❌ 错误，正确答案是: {correct_answer}")
            update_word_stats(word["eng"], wrong_inc=1, last_seen=time.time())

        print(f"📊 当前正确率：{correct_count}/{total} = {correct_count/total:.2%}")
        print("-" * 30)

def show_stats():
    words = load_words()
    total = sum(w["correct"] + w["wrong"] for w in words)
    correct = sum(w["correct"] for w in words)

    print("\n📊 总体统计")
    print("-" * 20)
    print(f"总练习次数：{total}")
    if total > 0:
        print(f"正确率：{correct/total:.2%}")

def show_wrong_words():
    words = load_words()
    wrong_words = [w for w in words if w["wrong"] > 0]

    print("\n📚 错词本")
    print("-" * 20)
    if not wrong_words:
        print("暂无错词")
        return

    for w in wrong_words:
        print(f"{w['eng']} - {w['chn']} (错 {w['wrong']} 次)")

def import_words_from_file():
    path = input("请输入要导入的文件路径: ").strip()
    import_words(path)

def main():
    init_db()  # 只建表一次

    while True:
        print("\n====================")
        print("🌐 英汉互译小工具")
        print("====================")
        print("1️⃣ 英译汉练习")
        print("2️⃣ 汉译英练习")
        print("3️⃣ 查看统计")
        print("4️⃣ 查看错词本")
        print("5️⃣ 导入单词文件")
        print("6️⃣ 退出")

        choice = input("请选择：").strip()
        if choice == "1":
            translation_mode(direction="eng2chn")
        elif choice == "2":
            translation_mode(direction="chn2eng")
        elif choice == "3":
            show_stats()
        elif choice == "4":
            show_wrong_words()
        elif choice == "5":
            import_words_from_file()
        elif choice == "6":
            print("退出程序")
            break
        else:
            print("输入无效，请重试")
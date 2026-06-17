def generate_advice(total, correct_count, data):
    if total == 0:
        return "先开始练习吧～"

    accuracy = correct_count / total
    total_wrong_words = sum(1 for v in data.values() if v["wrong"] > 0)

    advice = []

    if accuracy < 0.5:
        advice.append("当前正确率较低，建议优先复习错词")
    elif accuracy < 0.8:
        advice.append("正确率一般，可以继续练习并巩固")
    else:
        advice.append("正确率较高，可以尝试新词")

    if total_wrong_words > 10:
        advice.append("错词较多，建议开启错词强化模式")
    elif total_wrong_words > 0:
        advice.append("有部分错词，建议定期复习")
    else:
        advice.append("暂无错词，状态很好")

    wrong_attempts = sum(v["wrong"] for v in data.values())
    correct_attempts = sum(v["correct"] for v in data.values())

    if wrong_attempts > correct_attempts:
        advice.append("错误次数多于正确次数，建议降低节奏")

    return "\n- " + "\n- ".join(advice)
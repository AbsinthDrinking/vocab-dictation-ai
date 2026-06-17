import random
import time

def calc_weight(info):
    now = time.time()
    return (info["wrong"] + 1) ** 2 + (now - info["last_seen"]) * 0.0002 - info["correct"] * 0.7

def pick_word(data, words, last_word=None, only_wrong=False):
    candidates = words

    if only_wrong:
        candidates = [w for w in words if data[w["eng"]]["wrong"] > 0]
        if not candidates:
            print("暂无错词，本次使用全量词库")
            candidates = words

    if last_word in candidates and len(candidates) > 1:
        candidates = [w for w in candidates if w != last_word]

    weights = [max(0.1, calc_weight(data[w["eng"]])) for w in candidates]
    return random.choices(candidates, weights=weights, k=1)[0]
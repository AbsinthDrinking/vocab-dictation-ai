from fastapi import APIRouter, HTTPException
from models.schemas import PracticeRequest, PracticeResponse, NextWordResponse
from storage.word_repo import word_repo
from storage.exercise_repo import exercise_repo
from storage.mistake_repo import mistake_repo
from storage.mastery_repo import mastery_repo
from storage.db import db

import sys
import os
import random

# 引入项目根 core 算法
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from core.scheduler import calc_weight, pick_word

router = APIRouter()
DEFAULT_USER_ID = 1


@router.get("/next-word", response_model=NextWordResponse)
async def get_next_word(mode: str = "en2zh", only_wrong: bool = False):
    """
    获取下一个练习单词（权重算法选词）
    - mode: en2zh | zh2en
    - only_wrong: 仅复习错词
    """
    conn = db.get_connection()
    cursor = conn.cursor()

    # 加载所有单词 + 练习统计，拼成 core/scheduler.py 期望的数据格式
    cursor.execute("""
        SELECT w.text AS eng, w.meaning AS chn, w.difficulty, w.tags,
               COALESCE(SUM(CASE WHEN e.correct = 1 THEN 1 ELSE 0 END), 0) AS correct,
               COALESCE(SUM(CASE WHEN e.correct = 0 THEN 1 ELSE 0 END), 0) AS wrong,
               COALESCE(MAX(strftime('%s', e.timestamp)), 0) AS last_seen
        FROM words w
        LEFT JOIN exercises e ON w.text = e.word_text AND e.user_id = ?
        GROUP BY w.text
    """, (DEFAULT_USER_ID,))
    rows = cursor.fetchall()
    words = [dict(r) for r in rows]

    if not words:
        raise HTTPException(status_code=404, detail="词库为空，请先导入单词")

    # 构建 core/scheduler.py 需要的 data 字典: {eng: {correct, wrong, last_seen}}
    data = {}
    for w in words:
        data[w["eng"]] = {
            "correct": int(w.get("correct", 0)),
            "wrong": int(w.get("wrong", 0)),
            "last_seen": float(w.get("last_seen", 0)),
        }

    # 用核心算法选词
    picked = pick_word(data, words, only_wrong=only_wrong)
    if not picked:
        picked = random.choice(words)

    return NextWordResponse(
        word_text=picked["eng"],
        meaning=picked["chn"],
        difficulty=picked.get("difficulty", 1),
        tags=picked.get("tags"),
    )


@router.post("/submit", response_model=PracticeResponse)
async def submit_practice(req: PracticeRequest):
    """
    提交练习答案
    """
    # 查单词
    word = word_repo.get_word(req.word_text)
    if not word:
        raise HTTPException(status_code=404, detail=f"单词 '{req.word_text}' 不存在")

    # 判断正误（简单字符串比对 + 模糊匹配）
    correct_answer = word["meaning"]
    user_answer = req.user_answer.strip()
    is_correct = _check_answer(user_answer, correct_answer, req.direction, req.word_text)

    # 写入练习记录
    exercise_repo.record(
        user_id=DEFAULT_USER_ID,
        word_text=req.word_text,
        answer=user_answer,
        correct=is_correct,
        direction=req.direction,
    )

    # 计算该单词当前统计数据
    stats = exercise_repo.get_word_stats(DEFAULT_USER_ID, req.word_text)
    total = stats["attempts"]
    correct_cnt = stats["correct"]
    score = round(correct_cnt / total, 2) if total > 0 else 0.0

    # 更新掌握度
    mastery_repo.upsert(DEFAULT_USER_ID, req.word_text, score)

    # 如果答错，记录到错词本
    if not is_correct:
        mistake_repo.record(DEFAULT_USER_ID, req.word_text)

    # 如果连续答对多次，从错词本移除
    if is_correct and total >= 3 and score >= 0.8:
        mistake_repo.remove(DEFAULT_USER_ID, req.word_text)

    if is_correct:
        message = "✅ 回答正确！"
    else:
        message = f"❌ 正确答案是: {correct_answer}"

    return PracticeResponse(
        correct=is_correct,
        correct_answer=correct_answer,
        message=message,
    )


def _check_answer(user_answer: str, correct_answer: str, direction: str, word_text: str) -> bool:
    """判断答案是否正确"""
    ua = user_answer.lower().strip()
    ca = correct_answer.lower().strip()

    if ua == ca:
        return True

    # 英→中：检查中文释义是否包含用户答案
    if direction == "en2zh":
        return ua in ca or ca in ua

    # 中→英：直接比对
    return ua == ca or ua == word_text.lower()

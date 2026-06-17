from fastapi import APIRouter, Query
from models.schemas import (
    StatsOverview, TrendItem, TrendResponse, WordStatsResponse,
    MistakeItem, MistakesResponse, MasteryItem, MasteryResponse,
)
from storage.exercise_repo import exercise_repo
from storage.mistake_repo import mistake_repo
from storage.mastery_repo import mastery_repo

router = APIRouter()
DEFAULT_USER_ID = 1


@router.get("/streak")
async def get_streak():
    """计算连续练习天数"""
    from storage.db import db
    from datetime import datetime, timedelta
    conn = db.get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT DISTINCT date(timestamp) as practice_date
        FROM exercises WHERE user_id = ?
        ORDER BY practice_date DESC
    """, (DEFAULT_USER_ID,))
    rows = cursor.fetchall()
    dates = [r["practice_date"] for r in rows]

    if not dates:
        return {"streak": 0, "today_practiced": False}

    today = datetime.now().strftime("%Y-%m-%d")
    streak = 0
    check = datetime.now()
    for d in dates:
        expected = check.strftime("%Y-%m-%d")
        if d == expected:
            streak += 1
            check -= timedelta(days=1)
        elif d == (check - timedelta(days=1)).strftime("%Y-%m-%d"):
            # 允许一天内中断（处理跨天情况）
            streak += 1
            check -= timedelta(days=2)
        else:
            break

    return {
        "streak": streak,
        "today_practiced": dates[0] == today if dates else False,
    }


@router.get("/overview", response_model=StatsOverview)
async def get_stats_overview():
    """获取统计概览"""
    overview = exercise_repo.get_overview(DEFAULT_USER_ID)
    mistake_count = mistake_repo.get_mistake_count(DEFAULT_USER_ID)
    m_stats = mastery_repo.get_mastery_stats(DEFAULT_USER_ID)

    return StatsOverview(
        total_attempts=overview["total_attempts"],
        correct_count=overview["correct_count"],
        accuracy=overview["accuracy"],
        today_attempts=overview["today_attempts"],
        today_correct=overview["today_correct"],
        mistake_count=mistake_count,
        mastered_count=m_stats["total_mastered_words"],
    )


@router.get("/trend", response_model=TrendResponse)
async def get_stats_trend(days: int = Query(7, ge=1, le=90)):
    """获取最近 N 天的统计趋势"""
    data = exercise_repo.get_trend(DEFAULT_USER_ID, days)
    return TrendResponse(
        days=days,
        data=[TrendItem(**d) for d in data],
    )


@router.get("/word-stats/{word_text}", response_model=WordStatsResponse)
async def get_word_stats(word_text: str):
    """获取指定单词的练习统计"""
    stats = exercise_repo.get_word_stats(DEFAULT_USER_ID, word_text)
    return WordStatsResponse(**stats)


@router.get("/mistakes", response_model=MistakesResponse)
async def get_mistakes():
    """获取错词列表"""
    mistakes = mistake_repo.get_user_mistakes(DEFAULT_USER_ID)
    return MistakesResponse(
        mistakes=[
            MistakeItem(
                word_text=m["word_text"],
                meaning=m.get("meaning"),
                wrong_count=m["wrong_count"],
                last_wrong=m.get("last_wrong"),
                difficulty=m.get("difficulty", 1),
                tags=m.get("tags"),
            )
            for m in mistakes
        ],
        total=len(mistakes),
    )


@router.get("/mastery", response_model=MasteryResponse)
async def get_mastery_list():
    """获取掌握度列表"""
    items = mastery_repo.get_user_mastery(DEFAULT_USER_ID)
    stats = mastery_repo.get_mastery_stats(DEFAULT_USER_ID)
    return MasteryResponse(
        items=[
            MasteryItem(
                word_text=m["word_text"],
                meaning=m.get("meaning"),
                score=round(m["score"] * 100, 1),
                next_review=m.get("next_review"),
                last_review=m.get("last_review"),
                difficulty=m.get("difficulty", 1),
            )
            for m in items
        ],
        total=stats["total_mastered_words"],
        average_score=stats["average_score"],
    )

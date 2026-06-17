from fastapi import APIRouter
from datetime import datetime, timedelta
from storage.db import db
from storage.mastery_repo import mastery_repo
from storage.mistake_repo import mistake_repo
from storage.plan_repo import plan_repo

router = APIRouter()
DEFAULT_USER_ID = 1


@router.get("/today")
async def get_today_plan():
    """获取今日计划（基于掌握度到期单词 + 错词）"""
    due_review = mastery_repo.get_words_due_for_review(DEFAULT_USER_ID)
    mistakes = mistake_repo.get_user_mistakes(DEFAULT_USER_ID)
    existing_plan = plan_repo.get_today_plan(DEFAULT_USER_ID)

    today = datetime.now().strftime("%Y-%m-%d")
    tasks = []

    # 错词任务
    if mistakes:
        tasks.append({
            "id": f"review_{today}",
            "title": "错词复习",
            "type": "review",
            "count": len(mistakes),
            "words": [m["word_text"] for m in mistakes],
        })

    # 到期复习任务
    if due_review:
        review_words = [w["word_text"] for w in due_review if w["word_text"] not in
                        [m["word_text"] for m in mistakes]]
        if review_words:
            tasks.append({
                "id": f"due_{today}",
                "title": "到期复习",
                "type": "review",
                "count": len(review_words),
                "words": review_words,
            })

    return {
        "date": today,
        "tasks": tasks,
        "plan": existing_plan,
        "total_words": sum(t["count"] for t in tasks),
    }


@router.post("/generate")
async def generate_plan():
    """基于掌握度数据生成未来复习计划"""
    from storage.word_repo import word_repo

    conn = db.get_connection()
    cursor = conn.cursor()

    # 获取掌握度低的单词
    low_mastery = mastery_repo.get_user_mastery(DEFAULT_USER_ID)
    low_mastery = [m for m in low_mastery if m["score"] < 0.7]

    if not low_mastery:
        # 从词库中随机抽取新词
        all_words = word_repo.get_all_words(0, 50)
        if not all_words:
            return {"message": "词库为空"}
        word_texts = [w["text"] for w in all_words[:20]]
    else:
        word_texts = [m["word_text"] for m in low_mastery[:20]]

    # 生成未来 3 天的计划
    created = []
    for i in range(3):
        scheduled = datetime.now() + timedelta(days=i)
        chunk = word_texts[i * 7: (i + 1) * 7] if len(word_texts) > 7 else word_texts
        if chunk:
            plan_repo.create_plan(DEFAULT_USER_ID, chunk, scheduled)
            created.append({
                "date": scheduled.strftime("%Y-%m-%d"),
                "word_count": len(chunk),
            })

    return {"message": f"已生成 {len(created)} 天计划", "plans": created}


@router.get("/list")
async def list_plans():
    """获取所有计划"""
    plans = plan_repo.get_user_plans(DEFAULT_USER_ID)
    return {"plans": plans}

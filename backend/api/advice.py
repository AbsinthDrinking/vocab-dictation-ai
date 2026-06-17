from fastapi import APIRouter
from models.schemas import (
    AdviceResponse, WeakAreasResponse, WeakAreaItem,
    AIReportRequest, AIReportResponse,
)
from storage.exercise_repo import exercise_repo
from storage.mistake_repo import mistake_repo
from storage.mastery_repo import mastery_repo
from storage.db import db

import sys
import os

# 引入项目根 core 算法
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from core.advice import generate_advice

router = APIRouter()
DEFAULT_USER_ID = 1


@router.get("/personalized", response_model=AdviceResponse)
async def get_personalized_advice():
    """获取个性化学习建议（基于真实数据 + 核心算法）"""
    overview = exercise_repo.get_overview(DEFAULT_USER_ID)
    mistakes = mistake_repo.get_user_mistakes(DEFAULT_USER_ID)
    mastery_stats = mastery_repo.get_mastery_stats(DEFAULT_USER_ID)

    # 构造 core/advice.py 需要的入参格式
    data_dict = {}
    for m in mistakes:
        data_dict[m["word_text"]] = {
            "correct": 0,
            "wrong": m["wrong_count"],
            "last_seen": 0,
        }

    # 调用核心建议算法
    advice_text = generate_advice(
        total=overview["total_attempts"],
        correct_count=overview["correct_count"],
        data=data_dict,
    )

    # 基于真实数据生成推荐列表
    recommendations = []
    if overview["accuracy"] < 60:
        recommendations.append("正确率偏低，建议先集中复习错词本中的单词")
    if len(mistakes) > 10:
        recommendations.append(f"有 {len(mistakes)} 个错词待复习，建议开启「仅复习错词」模式")
    if mastery_stats["average_score"] < 50:
        recommendations.append("整体掌握度较低，建议降低每日新词量，优先巩固已学单词")
    if overview["today_attempts"] < 10:
        recommendations.append("今日练习量较少，建议至少完成 20 词再休息")
    if overview["accuracy"] >= 80 and len(mistakes) <= 3:
        recommendations.append("表现优秀！可以尝试导入更高级别的词库")
    if not recommendations:
        recommendations.append("保持当前节奏，继续加油！")

    return AdviceResponse(
        advice=advice_text.replace("\n- ", "\n• ").strip(),
        recommendations=recommendations,
    )


@router.get("/weak-areas", response_model=WeakAreasResponse)
async def get_weak_areas():
    """获取薄弱环节分析（按 tags/difficulty 分组）"""
    conn = db.get_connection()
    cursor = conn.cursor()

    # 按标签分组统计正确率
    cursor.execute("""
        SELECT w.tags,
               COUNT(*) as total,
               SUM(CASE WHEN e.correct = 1 THEN 1 ELSE 0 END) as correct
        FROM exercises e
        JOIN words w ON e.word_text = w.text
        WHERE e.user_id = ? AND w.tags IS NOT NULL
        GROUP BY w.tags
        ORDER BY (CAST(SUM(CASE WHEN e.correct = 1 THEN 1 ELSE 0 END) AS REAL) / COUNT(*)) ASC
    """, (DEFAULT_USER_ID,))
    rows = cursor.fetchall()

    areas = []
    for row in rows:
        total = row["total"] or 1
        correct = row["correct"] or 0
        accuracy = round(correct / total * 100, 1)
        areas.append(WeakAreaItem(
            category=row["tags"] or "未分类",
            accuracy=accuracy,
        ))

    if not areas:
        areas = [WeakAreaItem(category="暂无数据", accuracy=0.0)]

    return WeakAreasResponse(weak_areas=areas)


@router.post("/ai-report", response_model=AIReportResponse)
async def generate_ai_report(req: AIReportRequest):
    """
    AI 生成学习报告

    TODO: 接入 Claude / OpenAI API
    用户需要自行填入 API Key 和调用逻辑。
    当前返回基于本地统计数据的规则化报告。
    """
    overview = exercise_repo.get_overview(DEFAULT_USER_ID)
    mistakes = mistake_repo.get_user_mistakes(DEFAULT_USER_ID)
    mastery_stats = mastery_repo.get_mastery_stats(DEFAULT_USER_ID)

    # 规则化总结（后续替换为 LLM 生成）
    if overview["total_attempts"] == 0:
        return AIReportResponse(
            summary="尚未开始练习，请先完成至少一次练习后再生成报告。",
            strengths=[],
            suggestions=["开始第一次练习"],
        )

    summary = (
        f"在{req.report_type}统计周期内，你共完成 {overview['total_attempts']} 次练习，"
        f"正确率 {overview['accuracy']}%。"
        f"当前错词 {len(mistakes)} 个，"
        f"平均掌握度 {mastery_stats['average_score']}%。"
    )

    strengths = []
    if overview["accuracy"] >= 80:
        strengths.append("正确率优秀")
    if overview["today_attempts"] >= 20:
        strengths.append("保持稳定的每日练习量")

    suggestions = []
    if len(mistakes) > 0:
        suggestions.append(f"复习 {len(mistakes)} 个错词")
    if mastery_stats["average_score"] < 50:
        suggestions.append("重点巩固低掌握度单词")

    # TODO: 在此处接入 LLM API
    # from core.ai_engine import AIEngine
    # engine = AIEngine(api_key="...")
    # ai_result = await engine.generate_report(overview, mistakes, mastery_stats)
    # summary = ai_result.summary
    # strengths = ai_result.strengths
    # suggestions = ai_result.suggestions

    from datetime import datetime
    return AIReportResponse(
        summary=summary,
        strengths=strengths,
        suggestions=suggestions,
        generated_at=datetime.now().isoformat(),
    )

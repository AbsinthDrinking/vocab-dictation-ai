from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


# ==================== 单词 ====================

class WordSchema(BaseModel):
    text: str
    meaning: str
    difficulty: int = 1
    tags: Optional[str] = None
    example: Optional[str] = None
    created_at: Optional[str] = None


class WordListResponse(BaseModel):
    total: int
    skip: int
    limit: int
    words: List[WordSchema]


# ==================== 练习 ====================

class PracticeRequest(BaseModel):
    word_text: str
    user_answer: str
    direction: str = "en2zh"  # en2zh | zh2en


class PracticeResponse(BaseModel):
    correct: bool
    correct_answer: str
    message: str


class NextWordResponse(BaseModel):
    word_text: str
    meaning: str
    difficulty: int = 1
    tags: Optional[str] = None


# ==================== 统计 ====================

class StatsOverview(BaseModel):
    total_attempts: int = 0
    correct_count: int = 0
    accuracy: float = 0.0
    today_attempts: int = 0
    today_correct: int = 0
    mistake_count: int = 0
    mastered_count: int = 0


class TrendItem(BaseModel):
    date: str
    total: int
    correct: int


class TrendResponse(BaseModel):
    days: int
    data: List[TrendItem]


class WordStatsResponse(BaseModel):
    word_text: str
    attempts: int
    correct: int
    accuracy: float


# ==================== 错词 ====================

class MistakeItem(BaseModel):
    word_text: str
    meaning: Optional[str] = None
    wrong_count: int
    last_wrong: Optional[str] = None
    difficulty: int = 1
    tags: Optional[str] = None


class MistakesResponse(BaseModel):
    mistakes: List[MistakeItem]
    total: int


# ==================== 掌握度 ====================

class MasteryItem(BaseModel):
    word_text: str
    meaning: Optional[str] = None
    score: float
    next_review: Optional[str] = None
    last_review: Optional[str] = None
    difficulty: int = 1


class MasteryResponse(BaseModel):
    items: List[MasteryItem]
    total: int
    average_score: float


# ==================== 学习计划 ====================

class PlanItem(BaseModel):
    word_texts: List[str]
    scheduled_at: str
    completed: bool = False


class PlanResponse(BaseModel):
    plans: List[PlanItem]


# ==================== 建议 / AI ====================

class AdviceResponse(BaseModel):
    advice: str
    recommendations: List[str]


class WeakAreaItem(BaseModel):
    category: str
    accuracy: float


class WeakAreasResponse(BaseModel):
    weak_areas: List[WeakAreaItem]


class AIReportRequest(BaseModel):
    report_type: str = "weekly"  # weekly | monthly | custom


class AIReportResponse(BaseModel):
    summary: str
    strengths: List[str] = []
    suggestions: List[str] = []
    generated_at: Optional[str] = None

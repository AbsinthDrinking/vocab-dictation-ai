from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os

from storage.db import db
from api import practice, stats, words, advice, plans


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期：启动时初始化数据库"""
    # 建表 + 默认用户
    db.init_db()

    # 自动导入种子词库
    seed_path = os.path.join(os.path.dirname(__file__), "..", "words", "words.txt")
    seed_path = os.path.normpath(seed_path)
    imported = db.seed_words(seed_path)
    if imported:
        print(f"[OK] Imported {imported} words from words.txt")
    else:
        print("[OK] Words table not empty, skip seed import")

    print("[OK] Database ready")
    yield


app = FastAPI(
    title="Vocabulary Dictation AI",
    description="一个智能词汇听写练习系统",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(practice.router, prefix="/api/practice", tags=["练习"])
app.include_router(stats.router, prefix="/api/stats", tags=["统计"])
app.include_router(words.router, prefix="/api/words", tags=["词库"])
app.include_router(advice.router, prefix="/api/advice", tags=["AI 建议"])
app.include_router(plans.router, prefix="/api/plans", tags=["学习计划"])


@app.get("/")
def read_root():
    return {
        "message": "Welcome to Vocabulary Dictation AI",
        "docs_url": "/docs",
    }


@app.get("/health")
def health_check():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

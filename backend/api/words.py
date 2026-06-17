from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from models.schemas import WordSchema, WordListResponse
from storage.word_repo import word_repo
from pydantic import BaseModel

router = APIRouter()


class ImportRequest(BaseModel):
    file_path: str


@router.get("/list", response_model=WordListResponse)
async def get_words(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    keyword: Optional[str] = None,
):
    """获取单词列表（分页 + 搜索）"""
    if keyword:
        words = word_repo.search_words(keyword, limit)
        total = len(words)
    else:
        words = word_repo.get_all_words(skip, limit)
        total = word_repo.get_total_count()

    return WordListResponse(
        total=total,
        skip=skip,
        limit=limit,
        words=[WordSchema(**w) for w in words],
    )


@router.get("/{word_text}", response_model=WordSchema)
async def get_word(word_text: str):
    """获取单个单词详情"""
    word = word_repo.get_word(word_text)
    if not word:
        raise HTTPException(status_code=404, detail=f"单词 '{word_text}' 不存在")
    return WordSchema(**word)


@router.post("/import")
async def import_words(req: ImportRequest):
    """导入单词（支持 txt/csv 文件）"""
    count = word_repo.import_from_file(req.file_path)
    if count < 0:
        raise HTTPException(status_code=400, detail=f"文件不存在: {req.file_path}")
    return {
        "message": f"成功导入 {count} 个单词",
        "count": count,
    }


@router.post("/add", response_model=WordSchema)
async def add_word(word: WordSchema):
    """手动添加单个单词"""
    result = word_repo.add_word(
        text=word.text,
        meaning=word.meaning,
        difficulty=word.difficulty,
        tags=word.tags,
        example=word.example,
    )
    if result is None:
        raise HTTPException(status_code=409, detail=f"单词 '{word.text}' 已存在")
    return word


@router.delete("/{word_text}")
async def delete_word(word_text: str):
    """删除单词"""
    from storage.db import db
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM words WHERE text = ?", (word_text,))
    conn.commit()
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail=f"单词 '{word_text}' 不存在")
    return {"message": f"已删除 '{word_text}'"}

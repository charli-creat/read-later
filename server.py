"""
稍后读 - 后端服务
职责：接收前端的请求，把文章存到数据库，提供查询/删除接口

技术栈：FastAPI（Web框架）+ SQLite（轻量数据库）
"""

import sqlite3
from datetime import datetime
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

# ===== 创建 FastAPI 应用 =====
app = FastAPI()

# ===== 数据库初始化 =====
DB_NAME = "articles.db"


def get_db():
    """连接数据库，每次请求用完就关"""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # 让查询结果可以按字段名取值
    return conn


def init_db():
    """首次运行时自动建表"""
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT,
            content TEXT,
            created_at TEXT
        )
    """)
    conn.commit()
    conn.close()


# 启动时建表
init_db()


# ===== 数据模型（定义前端传来的数据格式）=====
class ArticleCreate(BaseModel):
    url: str = ""
    content: str = ""


# ===== API 接口 =====

@app.get("/api/articles")
def list_articles():
    """获取所有文章（按时间倒序，最新的在前）"""
    conn = get_db()
    articles = conn.execute(
        "SELECT * FROM articles ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return [dict(a) for a in articles]


@app.post("/api/articles")
def create_article(article: ArticleCreate):
    """保存新文章"""
    conn = get_db()
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    cursor = conn.execute(
        "INSERT INTO articles (url, content, created_at) VALUES (?, ?, ?)",
        (article.url, article.content, now)
    )
    conn.commit()
    conn.close()
    return {"id": cursor.lastrowid, "message": "保存成功"}


@app.delete("/api/articles/{article_id}")
def delete_article(article_id: int):
    """删除文章"""
    conn = get_db()
    conn.execute("DELETE FROM articles WHERE id = ?", (article_id,))
    conn.commit()
    conn.close()
    return {"message": "删除成功"}


# ===== 提供前端页面 =====
# 把 index.html 作为首页返回
@app.get("/")
def serve_index():
    return FileResponse("index.html")


# ===== 启动服务 =====
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)

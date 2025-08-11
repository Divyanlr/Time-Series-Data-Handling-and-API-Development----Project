import os
from datetime import datetime
from typing import List, Optional, Dict, Any

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from dateutil import parser as dtparser
from fastapi.middleware.cors import CORSMiddleware

MONGO_URI = os.getenv("MONGO_URI", "mongodb://root:example@localhost:27017")
DB_NAME = os.getenv("MONGO_DB", "turbit")

client = MongoClient(MONGO_URI)
db = client[DB_NAME]

app = FastAPI(title="Turbit Task API", version="1.0.0")

# CORS for local dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class PostUserCount(BaseModel):
    userId: int
    totalPosts: int

class PostCommentsCount(BaseModel):
    postId: int
    totalComments: int

@app.get("/health")
def health():
    try:
        # a quick ping by listing collections
        _ = db.list_collection_names()
        return {"status": "ok"}
    except PyMongoError as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/stats/posts-per-user", response_model=List[PostUserCount])
def posts_per_user():
    pipe = [
        {"$group": {"_id": "$userId", "total": {"$sum": 1}}},
        {"$project": {"userId": "$_id", "totalPosts": "$total", "_id": 0}},
        {"$sort": {"userId": 1}},
    ]
    data = list(db.posts.aggregate(pipe))
    return data

@app.get("/stats/comments-per-post", response_model=List[PostCommentsCount])
def comments_per_post():
    pipe = [
        {"$group": {"_id": "$postId", "total": {"$sum": 1}}},
        {"$project": {"postId": "$_id", "totalComments": "$total", "_id": 0}},
        {"$sort": {"postId": 1}},
    ]
    data = list(db.comments.aggregate(pipe))
    return data

def parse_iso(ts: str) -> datetime:
    try:
        return dtparser.isoparse(ts)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid datetime format: {ts}")

@app.get("/turbines")
def get_turbine_readings(
    tid: str = Query(..., description="Turbine id, e.g., T1 or T2"),
    date_from: Optional[str] = Query(None, description="ISO datetime inclusive"),
    date_to: Optional[str] = Query(None, description="ISO datetime inclusive"),
    limit: int = Query(2000, ge=1, le=20000),
):
    q: Dict[str, Any] = {"turbine_id": tid}
    if date_from or date_to:
        rng: Dict[str, Any] = {}
        if date_from:
            rng["$gte"] = parse_iso(date_from)
        if date_to:
            rng["$lte"] = parse_iso(date_to)
        q["ts"] = rng

    cur = db.turbine_readings.find(q).sort("ts", 1).limit(limit)
    items = []
    for d in cur:
        items.append({
            "turbine_id": d.get("turbine_id"),
            "ts": d.get("ts").isoformat() if isinstance(d.get("ts"), datetime) else d.get("ts"),
            "wind_speed": d.get("wind_speed"),
            "power": d.get("power"),
        })
    return {"count": len(items), "items": items}

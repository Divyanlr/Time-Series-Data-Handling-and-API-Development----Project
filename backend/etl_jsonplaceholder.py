"""
Fetch data from jsonplaceholder and load into MongoDB.
Collections: users, posts, comments
"""

import os
import requests
from pymongo import MongoClient

MONGO_URI = os.getenv("MONGO_URI", "mongodb://root:example@localhost:27017")
DB_NAME = os.getenv("MONGO_DB", "turbit")

BASE = "https://jsonplaceholder.typicode.com"

def fetch(endpoint: str):
    r = requests.get(f"{BASE}/{endpoint}", timeout=30)
    r.raise_for_status()
    return r.json()

def main():
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]

    users = fetch("users")
    posts = fetch("posts")
    comments = fetch("comments")

    db.users.delete_many({})
    db.posts.delete_many({})
    db.comments.delete_many({})

    if users:
        db.users.insert_many(users)
    if posts:
        db.posts.insert_many(posts)
    if comments:
        db.comments.insert_many(comments)

    print(f"Loaded users={len(users)}, posts={len(posts)}, comments={len(comments)} into '{DB_NAME}'")

if __name__ == "__main__":
    main()

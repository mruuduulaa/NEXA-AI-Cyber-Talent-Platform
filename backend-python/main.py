# NEXA - FastAPI Backend
# Scanner ko API banaya hai

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import heapq
from collections import deque

# scanner.py se scan wala function la rahe hain
from scanner import scan_url

app = FastAPI(title="NEXA API")

# CORS - Frontend (3000) ko Backend (8000) se baat karne dena
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---- Models ----
class ScanRequest(BaseModel):
    url: str

class MatchRequest(BaseModel):
    required_skills: list[str]

# ---- Dummy Data - Baad me LeetCode API se aayega ----
user_skills = {
    "python": 85,
    "sql": 90,
    "java": 70,
    "dsa": 80,
    "html": 75
}

skill_graph = {
    "python": ["django", "flask", "pandas"],
    "sql": ["postgresql", "mysql"],
    "java": ["spring", "hibernate"],
    "dsa": ["graph", "heap", "hashmap"],
}

# ---- APIs ----
@app.get("/")
def home():
    return {"message": "NEXA is running"}

@app.post("/scan")
def do_scan(data: ScanRequest):
    # Scanner ko chalao
    results = scan_url(data.url)
    # Risk Score banao
    high_count = sum(1 for r in results if r["status"] == "FOUND")
    risk_score = high_count * 50
    if risk_score > 100:
        risk_score = 100
    return {
        "url": data.url,
        "risk_score": risk_score,
        "results": results
    }

@app.get("/skills/{leetcode_id}")
def get_skills(leetcode_id: str):
    # Heap se Top 3
    top = heapq.nlargest(3, user_skills.items(), key=lambda x: x[1])
    # BFS se Python se judi skills
    visited = set()
    q = deque(["python"])
    related = []
    while q:
        cur = q.popleft()
        if cur not in visited:
            visited.add(cur)
            related.append(cur)
            for n in skill_graph.get(cur, []):
                if n not in visited:
                    q.append(n)
    return {
        "leetcode_id": leetcode_id,
        "top_skills": [{"skill": k, "score": v} for k, v in top],
        "related_to_python": related
    }

@app.post("/match")
def match_startup(data: MatchRequest):
    score = 0
    for s in data.required_skills:
        if s in user_skills:
            score += user_skills[s]
    return {
        "required": data.required_skills,
        "match_score": score,
        "max_score": 200,
        "verdict": "Best Fit!" if score >= 150 else "Good Fit"
    }
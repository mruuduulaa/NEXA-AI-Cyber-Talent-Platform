# 【entity-NEXA¦canonical_name=NEXA】 - FastAPI Backend
# Scanner API + SQLite DB + LeetCode Real + JWT Login

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import heapq
from collections import deque
import sqlite3
import requests
import jwt
import datetime

SECRET = "【entity-nexa¦canonical_name=NEXA】-secret-key"

# Import scan function from scanner.py
from scanner import scan_url

app = FastAPI(title="【entity-NEXA¦canonical_name=NEXA】 API")

# CORS - Allow frontend to talk to backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---- SQLite DB ----
conn = sqlite3.connect("【entity-nexa¦canonical_name=NEXA】.db", check_same_thread=False)
conn.execute("CREATE TABLE IF NOT EXISTS scans (url TEXT, risk_score INTEGER)")
conn.commit()

# ---- Models ----
class ScanRequest(BaseModel):
    url: str

class MatchRequest(BaseModel):
    required_skills: list[str]

class LoginRequest(BaseModel):
    username: str
    password: str

# ---- Fallback Skills - Used only if LeetCode API fails ----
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
    results = scan_url(data.url)
    high_count = sum(1 for r in results if r["status"] == "FOUND")
    risk_score = high_count * 50
    if risk_score > 100:
        risk_score = 100
    conn.execute("INSERT INTO scans VALUES (?, ?)", (data.url, risk_score))
    conn.commit()
    return {
        "url": data.url,
        "risk_score": risk_score,
        "results": results
    }

@app.get("/history")
def get_history():
    rows = conn.execute("SELECT url, risk_score FROM scans").fetchall()
    return {"history": [{"url": r[0], "risk_score": r[1]} for r in rows]}

@app.get("/skills/{leetcode_id}")
def get_skills(leetcode_id: str):
    real_data = None
    try:
        query = {
            "query": """
            query getUserProfile($username: String!) {
                matchedUser(username: $username) {
                    submitStatsGlobal {
                        acSubmissionNum {
                            difficulty
                            count
                        }
                    }
                }
            }
            """,
            "variables": {"username": leetcode_id}
        }
        r = requests.post("https://leetcode.com/graphql", json=query, timeout=10)
        if r.status_code == 200:
            j = r.json()
            stats = j["data"]["matchedUser"]["submitStatsGlobal"]["acSubmissionNum"]
            d = {x["difficulty"]: x["count"] for x in stats}
            real_data = {
                "totalSolved": d.get("All", 0),
                "easySolved": d.get("Easy", 0),
                "mediumSolved": d.get("Medium", 0),
                "hardSolved": d.get("Hard", 0),
            }
    except Exception as e:
        print("LeetCode API error:", e)
        real_data = None

    if real_data and "totalSolved" in real_data:
        solved = real_data["totalSolved"]
        easy = real_data.get("easySolved", 0)
        medium = real_data.get("mediumSolved", 0)
        hard = real_data.get("hardSolved", 0)
        dsa_score = (easy * 1) + (medium * 3) + (hard * 5) + 50
        if dsa_score > 100:
            dsa_score = 100
        skills_to_use = {
            "python": 85,
            "sql": 90,
            "java": 70,
            "dsa": dsa_score,
            "html": 75
        }
    else:
        solved = 0
        easy = medium = hard = 0
        skills_to_use = user_skills

    top = heapq.nlargest(3, skills_to_use.items(), key=lambda x: x[1])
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
        "leetcode_solved": solved,
        "easy": easy,
        "medium": medium,
        "hard": hard,
        "is_real_leetcode": True if real_data else False,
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

# ---- JWT Login ----
@app.post("/login")
def login(data: LoginRequest):
    if data.username == "cosmia" and data.password == "nexa123":
        token = jwt.encode(
            {"user": data.username, "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=1)},
            SECRET,
            algorithm="HS256"
        )
        return {"message": "Login Success", "token": token}
    return {"message": "Login Failed - Wrong username/password"}

@app.get("/protected")
def protected(token: str):
    try:
        decoded = jwt.decode(token, SECRET, algorithms=["HS256"])
        return {"message": "Token is valid", "user": decoded["user"]}
    except:
        return {"message": "Token is invalid or expired"}
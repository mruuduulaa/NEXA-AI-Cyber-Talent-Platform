from fastapi import FastAPI, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from scanner import scan_website
import requests
import heapq
import sqlite3
import jwt
import datetime

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

SECRET_KEY = "【entity-nexa¦canonical_name=NEXA】-secret-key"

conn = sqlite3.connect("【entity-nexa¦canonical_name=NEXA】.db", check_same_thread=False)
conn.execute(
    "CREATE TABLE IF NOT EXISTS scans "
    "(id INTEGER PRIMARY KEY AUTOINCREMENT, url TEXT, risk_score INTEGER)"
)
conn.commit()

class ScanRequest(BaseModel):
    url: str

class SkillRequest(BaseModel):
    username: str

class MatchRequest(BaseModel):
    username: str
    required_skills: list[str]

class LoginRequest(BaseModel):
    username: str
    password: str

def fetch_leetcode(username):
    query = """
    query getUserProfile($username: String!) {
      matchedUser(username: $username) {
        submitStatsGlobal {
          acSubmissionNum {
            difficulty
            count
          }
        }
        tagProblemCounts {
          advanced { tagName problemsSolved }
          intermediate { tagName problemsSolved }
          fundamental { tagName problemsSolved }
        }
      }
    }
    """
    response = requests.post(
        "https://leetcode.com/graphql",
        json={"query": query, "variables": {"username": username}},
        headers={"Content-Type": "application/json"},
        timeout=10,
    )
    data = response.json()
    return data["data"]["matchedUser"]

def real_skills(username):
    user = fetch_leetcode(username)
    if not user:
        return None

    counts = {}
    for item in user["submitStatsGlobal"]["acSubmissionNum"]:
        counts[item["difficulty"]] = item["count"]

    easy = counts.get("Easy", 0)
    medium = counts.get("Medium", 0)
    hard = counts.get("Hard", 0)
    total = counts.get("All", 0)
    dsa_score = 50 + easy * 1 + medium * 3 + hard * 5

    skills = {}
    tags = user["tagProblemCounts"]
    for level in ["fundamental", "intermediate", "advanced"]:
        for tag in tags[level]:
            if tag["problemsSolved"] > 0:
                score = min(95, 40 + tag["problemsSolved"] * 10)
                skills[tag["tagName"]] = score

    return {
        "username": username,
        "leetcode_solved": total,
        "easy": easy,
        "medium": medium,
        "hard": hard,
        "dsa_score": dsa_score,
        "skills": skills,
        "is_real_leetcode": True,
    }

@app.get("/")
def home():
    return {"message": "【entity-NEXA¦canonical_name=NEXA】 is running"}

@app.post("/scan")
def scan(request: ScanRequest):
    result = scan_website(request.url)
    found = sum(1 for item in result if item["status"] == "FOUND")
    risk_score = found * 50
    conn.execute(
        "INSERT INTO scans (url, risk_score) VALUES (?, ?)",
        (request.url, risk_score),
    )
    conn.commit()
    return {"url": request.url, "results": result, "risk_score": risk_score}

@app.get("/history")
def history():
    rows = conn.execute(
        "SELECT id, url, risk_score FROM scans ORDER BY id DESC"
    ).fetchall()
    return [
        {"id": row[0], "url": row[1], "risk_score": row[2]} for row in rows
    ]

@app.post("/skills")
def skills(request: SkillRequest):
    data = real_skills(request.username)
    if not data:
        return {"is_real_leetcode": False, "message": "User not found"}

    top_skills = heapq.nlargest(
        3, data["skills"].items(), key=lambda item: item[1]
    )
    data["top_skills"] = [
        {"skill": name, "score": score} for name, score in top_skills
    ]
    return data

@app.post("/match")
def match(request: MatchRequest):
    data = real_skills(request.username)
    if not data:
        return {"is_real_leetcode": False, "message": "User not found"}

    user_skills = {name.lower() for name in data["skills"]}
    matched = []
    missing = []
    for skill in request.required_skills:
        if skill.strip().lower() in user_skills:
            matched.append(skill)
        else:
            missing.append(skill)

    total_required = len(request.required_skills)
    match_score = 0
    if total_required > 0:
        match_score = round(len(matched) / total_required * 100)

    if match_score >= 70:
        verdict = "Best Fit"
    elif match_score >= 40:
        verdict = "Good Fit"
    else:
        verdict = "Not a Fit Yet"

    return {
        "username": request.username,
        "required_skills": request.required_skills,
        "matched_skills": matched,
        "missing_skills": missing,
        "match_score": match_score,
        "verdict": verdict,
        "is_real_leetcode": True,
    }

@app.post("/login")
def login(request: LoginRequest):
    if request.username == "admin" and request.password == "admin123":
        token = jwt.encode(
            {
                "username": request.username,
                "exp": datetime.datetime.utcnow()
                + datetime.timedelta(hours=1),
            },
            SECRET_KEY,
            algorithm="HS256",
        )
        return {"token": token}
    return {"message": "Invalid username or password"}

@app.get("/protected")
def protected(authorization: str = Header(None)):
    try:
        token = authorization.replace("Bearer ", "")
        jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return {"message": "Token is valid"}
    except Exception:
        return {"message": "Token is invalid or expired"}
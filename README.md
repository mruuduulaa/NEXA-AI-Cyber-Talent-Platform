# NEXA — Neural Threat & Talent Exchange

**AI-powered Cyber Defense + Talent Matching Platform**

NEXA solves two real-world problems in one platform:
1. Companies struggle to find secure developers.
2. Developers have no single place to prove their real skills.

NEXA scans web applications for vulnerabilities and builds a Skill Graph from LeetCode & CodeChef data to match developers with startups.

## Key Features

### 1. Cyber Shield Scanner
- Scans a target URL for SQL Injection, XSS, Broken Authentication
- Generates Risk Score + Fix Suggestions
- Tested in isolated lab using Metasploitable 2

### 2. Skill Graph Engine
- Connects LeetCode & CodeChef profiles
- Builds Skill Graph using Graph Data Structure
- Uses Heap for Top Skills, HashMap for O(1) lookup, Trie for fast search
- Uses BFS to find related skills

### 3. Talent Match - Startup Zone
- Startups post ideas and hiring requirements
- AI-based matching connects startups with best-fit developers
- Y Combinator-style Pitch Generator
- LinkedIn & Wellfound-ready unified profile

## Tech Stack
Frontend: React.js, Tailwind CSS
Backend 1: Python, FastAPI
Backend 2: Java
Database: PostgreSQL + MongoDB
Python Libraries: requests, BeautifulSoup, pandas, scikit-learn, networkx
Tools: Git, GitHub, GitHub Actions (CI/CD)
Security Labs: PortSwigger Web Security Academy, Metasploitable 2
Competitive Coding: LeetCode, CodeChef

## How to Run
Backend (Python):
```bash
uvicorn main:app --reload --port 8000
```

Frontend:
```bash
npm start
```

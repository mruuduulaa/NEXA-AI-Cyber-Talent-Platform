import heapq
from collections import deque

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
    "html": ["css", "javascript"]
}

def get_top_skills(skills, n=3):
    top = heapq.nlargest(n, skills.items(), key=lambda x: x[1])
    return top

def bfs_related_skills(start_skill):
    visited = set()
    queue = deque([start_skill])
    related = []

    while queue:
        current = queue.popleft()
        if current not in visited:
            visited.add(current)
            related.append(current)
            for neighbour in skill_graph.get(current, []):
                if neighbour not in visited:
                    queue.append(neighbour)
    return related

def match_startup(required_skills):
    score = 0
    for skill in required_skills:
        if skill in user_skills:
            score += user_skills[skill]
    return score

if __name__ == "__main__":
    print("Top Skills:", get_top_skills(user_skills))
    print("Python se judi skills:", bfs_related_skills("python"))
    print("Startup Match Score:", match_startup(["python", "sql"]))

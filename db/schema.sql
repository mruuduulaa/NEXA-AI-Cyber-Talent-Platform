-- NEXA Database Schema
-- PostgreSQL

CREATE TABLE users (
  id SERIAL PRIMARY KEY,
  name VARCHAR(100),
  email VARCHAR(100) UNIQUE,
  password VARCHAR(200),
  leetcode_id VARCHAR(100),
  codechef_id VARCHAR(100),
  linkedin_url TEXT,
  wellfound_url TEXT
);

CREATE TABLE skills (
  id SERIAL PRIMARY KEY,
  name VARCHAR(100) UNIQUE
);

-- Many-to-Many relation ke liye junction table
CREATE TABLE user_skills (
  user_id INT REFERENCES users(id),
  skill_id INT REFERENCES skills(id),
  score INT,
  PRIMARY KEY(user_id, skill_id)
);

CREATE TABLE scans (
  id SERIAL PRIMARY KEY,
  user_id INT REFERENCES users(id),
  url TEXT,
  risk_score INT,
  report TEXT,
  created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE startups (
  id SERIAL PRIMARY KEY,
  name VARCHAR(100),
  idea TEXT,
  requirement TEXT
);

-- Fast search ke liye Index
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_scans_user ON scans(user_id);

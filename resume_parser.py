"""
Automated Resume Parser
------------------------
Project 2 of the Week-4 Industrial Project, 1-Month Python Developer
Internship, Codec Technologies.

Description : Extracts candidate details (name, email, phone, skills,
              education) from PDF/DOCX resumes and stores them in a
              searchable SQLite database.
Technologies: Python, pdfplumber (PDF text extraction), re (pattern
              matching), sqlite3 (storage)
Outcome     : Given a resume file, the script returns a structured
              dictionary of candidate details and saves it for later
              search/filtering by recruiters.
"""

import re
import sqlite3
import pdfplumber

DB_NAME = "resumes.db"

EMAIL_RE = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")
PHONE_RE = re.compile(r"(?:\+?\d{1,3}[-\s]?)?\d{10}")

# A small, extensible skill dictionary used for keyword matching.
SKILL_KEYWORDS = [
    "python", "java", "c++", "c", "sql", "html", "css", "javascript",
    "flask", "django", "react", "node.js", "pandas", "numpy", "machine learning",
    "deep learning", "tensorflow", "keras", "git", "github", "excel",
    "power bi", "aws", "docker", "linux", "rest api", "mongodb", "mysql",
]


def extract_text_from_pdf(file_path: str) -> str:
    text_chunks = []
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text() or ""
            text_chunks.append(page_text)
    return "\n".join(text_chunks)


def extract_name(text: str) -> str:
    """Heuristic: the first non-empty line that isn't an email/phone is
    usually the candidate's name at the top of the resume."""
    for line in text.splitlines():
        line = line.strip()
        if line and not EMAIL_RE.search(line) and not PHONE_RE.search(line):
            return line
    return "Not Found"


def extract_email(text: str) -> str:
    match = EMAIL_RE.search(text)
    return match.group(0) if match else "Not Found"


def extract_phone(text: str) -> str:
    match = PHONE_RE.search(text)
    return match.group(0) if match else "Not Found"


def extract_skills(text: str) -> list:
    """Match skills as whole words/phrases (word-boundary) to avoid false
    positives such as the letter 'c' matching inside unrelated words."""
    text_lower = text.lower()
    found = []
    for skill in SKILL_KEYWORDS:
        pattern = r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])"
        if re.search(pattern, text_lower):
            found.append(skill)
    return sorted(set(found))


def parse_resume(file_path: str) -> dict:
    text = extract_text_from_pdf(file_path)
    return {
        "name": extract_name(text),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "skills": extract_skills(text),
    }


# ---------------------------------------------------------------------
# Persistence layer
# ---------------------------------------------------------------------
def init_db():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            phone TEXT,
            skills TEXT
        )
    """)
    conn.commit()
    conn.close()


def save_candidate(data: dict):
    conn = sqlite3.connect(DB_NAME)
    conn.execute(
        "INSERT INTO candidates (name, email, phone, skills) VALUES (?, ?, ?, ?)",
        (data["name"], data["email"], data["phone"], ", ".join(data["skills"])),
    )
    conn.commit()
    conn.close()


if __name__ == "__main__":
    import sys
    init_db()
    if len(sys.argv) > 1:
        result = parse_resume(sys.argv[1])
        save_candidate(result)
        print(result)
    else:
        print("Usage: python resume_parser.py <path_to_resume.pdf>")

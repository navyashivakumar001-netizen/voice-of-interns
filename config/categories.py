"""
Voice of Interns™ — Configurable Taxonomies & Category Mappings

All keyword lists, complaint categories, suggestion categories,
and topic aliases live here so they can be updated without touching
analytics code.
"""

# ── Complaint Taxonomy ───────────────────────────────────────────────
# Maps a human-readable category to a list of keyword / phrase patterns.
# Detection is case-insensitive substring match (Phase 7 may upgrade to regex).
COMPLAINT_CATEGORIES: dict[str, list[str]] = {
    "Fast Teaching": [
        "too fast", "very fast", "speed up", "rushing", "rushed",
        "pace is fast", "going fast", "quickly",
    ],
    "Slow Teaching": [
        "too slow", "very slow", "dragging", "slow pace", "boring pace",
    ],
    "Poor Audio": [
        "audio", "sound issue", "can't hear", "voice not clear",
        "mic issue", "microphone", "poor sound",
    ],
    "Internet Issue": [
        "internet", "network", "connection", "lag", "buffering",
        "disconnect", "wifi",
    ],
    "Less Practical Content": [
        "more practical", "less practical", "no hands-on", "no practice",
        "only theory", "too theoretical", "need practical", "more examples",
        "not enough examples",
    ],
    "Assignment Difficulty": [
        "assignment difficult", "tough assignment", "hard assignment",
        "complex assignment", "assignment too hard",
    ],
    "Communication Problem": [
        "communication", "not clear", "hard to understand",
        "accent", "language barrier", "explain better",
    ],
    "Lack of Interaction": [
        "no interaction", "no engagement", "not interactive",
        "one way", "no questions", "no discussion",
    ],
    "Project Explanation": [
        "project not explained", "project unclear", "need project guidance",
        "project help", "project explanation",
    ],
    "Session Duration": [
        "too short", "too long", "session length", "duration",
        "need more time", "extend session",
    ],
}

# ── Suggestion Normalisation Map ─────────────────────────────────────
# Maps detected phrase patterns → normalised suggestion label.
SUGGESTION_CATEGORIES: dict[str, list[str]] = {
    "More Projects": [
        "more project", "live project", "real-world project",
        "practical project", "hands-on project", "real project",
    ],
    "More Practical Sessions": [
        "more practical", "hands-on", "practical session",
        "more practice", "lab session",
    ],
    "Interview Questions": [
        "interview question", "interview prep", "interview practice",
        "mock interview",
    ],
    "Recorded Sessions": [
        "recorded session", "record the session", "recording",
        "video recording", "playback",
    ],
    "More Assignments": [
        "more assignment", "extra assignment", "homework",
        "practice problem",
    ],
    "More Interaction": [
        "more interaction", "interactive", "discussion",
        "q&a", "question answer",
    ],
    "More Examples": [
        "more example", "real example", "code example",
        "demo", "demonstration",
    ],
    "Longer Sessions": [
        "longer session", "extend session", "more time",
        "increase duration",
    ],
    "Slower Explanation": [
        "slower", "slow down", "reduce pace", "take it slow",
    ],
}

# ── Topic Alias Normalisation ────────────────────────────────────────
# Maps variant spellings / abbreviations → canonical topic name.
TOPIC_ALIASES: dict[str, str] = {
    "ml": "Machine Learning",
    "machine learning": "Machine Learning",
    "ai": "Artificial Intelligence",
    "artificial intelligence": "Artificial Intelligence",
    "dl": "Deep Learning",
    "deep learning": "Deep Learning",
    "nlp": "Natural Language Processing",
    "natural language processing": "Natural Language Processing",
    "sql": "SQL",
    "advanced sql": "Advanced SQL",
    "power bi": "Power BI",
    "powerbi": "Power BI",
    "tableau": "Tableau",
    "python": "Python",
    "java": "Java",
    "javascript": "JavaScript",
    "js": "JavaScript",
    "react": "React",
    "reactjs": "React",
    "node": "Node.js",
    "nodejs": "Node.js",
    "node.js": "Node.js",
    "data science": "Data Science",
    "data analytics": "Data Analytics",
    "cloud": "Cloud Computing",
    "cloud computing": "Cloud Computing",
    "aws": "AWS",
    "azure": "Azure",
    "gcp": "GCP",
    "docker": "Docker",
    "kubernetes": "Kubernetes",
    "k8s": "Kubernetes",
    "devops": "DevOps",
    "git": "Git",
    "github": "GitHub",
    "excel": "Excel",
    "flask": "Flask",
    "django": "Django",
    "fastapi": "FastAPI",
    "mongodb": "MongoDB",
    "mongo": "MongoDB",
    "api": "API Development",
    "rest api": "API Development",
    "cyber security": "Cyber Security",
    "cybersecurity": "Cyber Security",
    "testing": "Software Testing",
    "manual testing": "Manual Testing",
    "automation testing": "Automation Testing",
    "selenium": "Selenium",
}

# ── Required Feedback Columns ───────────────────────────────────────
# Canonical column names expected after normalisation during ingestion.
REQUIRED_COLUMNS: list[str] = [
    "timestamp",
    "intern_name",
    "intern_id",
    "email",
    "college",
    "batch",
    "session_name",
    "trainer_name",
    "session_date",
    "trainer_rating",
    "session_rating",
    "practical_examples_rating",
    "communication_rating",
    "doubt_clarification_rating",
    "overall_satisfaction_rating",
    "session_understandable",
    "would_attend_again",
    "what_liked_most",
    "what_could_be_improved",
    "suggestions",
    "topics_to_learn_next",
]

# ── Column Name Mapping ─────────────────────────────────────────────
# Maps messy Google-Form column headers → canonical names above.
# Extend this dictionary as form headers change.
COLUMN_NAME_MAP: dict[str, str] = {
    "timestamp": "timestamp",
    "intern name": "intern_name",
    "intern id": "intern_id",
    "email": "email",
    "email address": "email",
    "college": "college",
    "college name": "college",
    "batch": "batch",
    "session name": "session_name",
    "session": "session_name",
    "trainer name": "trainer_name",
    "trainer": "trainer_name",
    "session date": "session_date",
    "date": "session_date",
    "trainer rating": "trainer_rating",
    "rate the trainer": "trainer_rating",
    "session rating": "session_rating",
    "rate the session": "session_rating",
    "practical examples rating": "practical_examples_rating",
    "rate practical examples": "practical_examples_rating",
    "communication rating": "communication_rating",
    "rate communication": "communication_rating",
    "doubt clarification rating": "doubt_clarification_rating",
    "rate doubt clarification": "doubt_clarification_rating",
    "overall satisfaction rating": "overall_satisfaction_rating",
    "overall satisfaction": "overall_satisfaction_rating",
    "was the session understandable": "session_understandable",
    "session understandable": "session_understandable",
    "would you attend another session by the same trainer": "would_attend_again",
    "would attend again": "would_attend_again",
    "what did you like most": "what_liked_most",
    "what liked most": "what_liked_most",
    "what could be improved": "what_could_be_improved",
    "what can be improved": "what_could_be_improved",
    "any suggestions": "suggestions",
    "suggestions": "suggestions",
    "which topics would you like to learn next": "topics_to_learn_next",
    "topics to learn next": "topics_to_learn_next",
    "topics you want to learn": "topics_to_learn_next",
}

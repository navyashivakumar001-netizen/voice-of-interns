"""
Voice of Interns™ — Synthetic Sample Feedback Dataset Generator

Generates a realistic, deterministic, synthetic training feedback CSV for
development and testing.  Uses the canonical column names from
config/categories.py so the generated file is directly compatible with the
ingestion pipeline.

Usage:
    python scripts/generate_sample_data.py

Output:
    data/raw/sample_feedback.csv
    data/raw/sample_data_manifest.md
"""

import csv
import hashlib
import os
import random
import sys
from datetime import datetime, timedelta
from pathlib import Path

# ── Ensure project root is importable ────────────────────────────────
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from config.categories import REQUIRED_COLUMNS  # noqa: E402

# ═══════════════════════════════════════════════════════════════════════
# Constants
# ═══════════════════════════════════════════════════════════════════════
RANDOM_SEED = 42
OUTPUT_DIR = PROJECT_ROOT / "data" / "raw"
OUTPUT_CSV = OUTPUT_DIR / "sample_feedback.csv"
MANIFEST_PATH = OUTPUT_DIR / "sample_data_manifest.md"

TARGET_VALID_RECORDS = 180
# Anomaly counts
N_DUPLICATES = 3
N_MISSING_OPTIONAL = 3
N_INVALID_RATINGS = 2
N_INCONSISTENT_BOOLEAN = 2
N_EXCESSIVE_SPACES = 2
N_EMOJI_RECORDS = 2
N_MIXED_CASE = 2
N_PUNCTUATION_HEAVY = 2

# Date range: Jan 2026 – Jun 2026
DATE_START = datetime(2026, 1, 5)
DATE_END = datetime(2026, 6, 28)

# ═══════════════════════════════════════════════════════════════════════
# Synthetic Entities
# ═══════════════════════════════════════════════════════════════════════

COLLEGES = [
    "Sri Krishna College of Engineering",
    "PSG College of Technology",
    "Anna University",
    "SRM Institute of Science and Technology",
    "VIT University",
    "Madras Institute of Technology",
    "Loyola College",
    "Kongu Engineering College",
]

BATCHES = ["Data Analytics", "Python Development", "MERN Stack", "Data Science"]

TRAINERS = {
    # name: personality profile used to skew ratings/feedback
    "Priya Sharma": {"strength": "communication", "weakness": None, "base_rating": 4.2},
    "Rajesh Kumar": {"strength": "practical", "weakness": "speed_fast", "base_rating": 3.8},
    "Ananya Iyer": {"strength": "overall", "weakness": None, "base_rating": 4.5},
    "Vikram Patel": {"strength": "practical", "weakness": "interaction", "base_rating": 3.6},
    "Meera Nair": {"strength": "communication", "weakness": "speed_slow", "base_rating": 4.0},
}

# Batch → sessions mapping
BATCH_SESSIONS: dict[str, list[str]] = {
    "Data Analytics": [
        "SQL Fundamentals",
        "Advanced SQL",
        "Power BI",
        "Tableau",
        "Data Visualization",
    ],
    "Python Development": [
        "Python Fundamentals",
        "Advanced Python",
        "REST API Development",
        "Git and GitHub",
    ],
    "MERN Stack": [
        "React Fundamentals",
        "Node.js Fundamentals",
        "REST API Development",
        "Git and GitHub",
    ],
    "Data Science": [
        "Python Fundamentals",
        "Data Analytics Fundamentals",
        "Machine Learning Introduction",
        "Data Visualization",
    ],
}

# Trainer → which batches they teach (ensures coverage)
TRAINER_BATCH_MAP: dict[str, list[str]] = {
    "Priya Sharma": ["Data Analytics", "Data Science"],
    "Rajesh Kumar": ["Python Development", "Data Science"],
    "Ananya Iyer": ["Data Analytics", "MERN Stack"],
    "Vikram Patel": ["MERN Stack", "Python Development"],
    "Meera Nair": ["Data Analytics", "Data Science"],
}

# ═══════════════════════════════════════════════════════════════════════
# Feedback Text Pools
# ═══════════════════════════════════════════════════════════════════════

POSITIVE_LIKED = [
    "The explanation was clear and easy to understand.",
    "Loved the real-world examples shared during the session.",
    "The practical exercises really helped me grasp the concepts.",
    "The trainer was very patient and answered all doubts thoroughly.",
    "The session was well-structured and covered all important topics.",
    "Excellent use of hands-on coding examples.",
    "The project demonstration was incredibly helpful.",
    "I appreciated the interactive approach to teaching.",
    "The pace was perfect and the content was very relevant.",
    "Great session! The trainer made complex topics simple.",
    "The code walkthroughs were very informative.",
    "I learned a lot of practical skills that I can apply immediately.",
    "Doubts were clarified patiently with good examples.",
    "Very engaging session with useful exercises.",
    "The trainer's communication was excellent and easy to follow.",
    "Good balance between theory and practical exercises.",
    "The live coding demo was the highlight of the session.",
    "The session gave me confidence to work on my own projects.",
    "Well-organized content with clear learning objectives.",
    "The Q&A session at the end was very valuable.",
]

NEUTRAL_LIKED = [
    "The session was okay, covered the basics.",
    "It was an average session with some useful points.",
    "The content was decent but could have been deeper.",
    "Some parts were interesting, others were repetitive.",
    "The session covered what was expected, nothing more.",
    "Standard training session with basic examples.",
]

NEGATIVE_IMPROVE = [
    "The concepts were explained too quickly, hard to keep up.",
    "The session needed more practical examples and less theory.",
    "The audio quality was poor and I could not hear clearly.",
    "There were internet issues and the session kept lagging.",
    "The trainer spoke too fast and did not pause for questions.",
    "The assignment was too difficult for the topics covered so far.",
    "Some explanations were hard to follow due to communication gaps.",
    "The session was not interactive, felt like a one-way lecture.",
    "The project implementation was not explained clearly enough.",
    "The session was too long and difficult to focus throughout.",
    "More hands-on practice would have been helpful.",
    "The pace was very slow and it felt boring after some time.",
    "The trainer should explain better and use simpler language.",
    "There was no discussion or Q&A during the session.",
    "The examples were outdated and not relevant to current industry practices.",
    "The session felt rushed and too many topics were crammed in.",
]

MIXED_IMPROVE = [
    "Good session overall, but could use more practical exercises.",
    "Content was fine, but the pace could be slightly slower.",
    "Useful session but please provide recorded sessions for revision.",
    "The theory was good but more code examples would help.",
    "Nice session, but some topics were covered too quickly.",
    "Decent session, but longer duration would be helpful.",
]

# Complaint-triggering improvement feedback (maps to complaint categories)
COMPLAINT_FEEDBACK: dict[str, list[str]] = {
    "Fast Teaching": [
        "The trainer explained too quickly and I could not follow.",
        "Please slow down, the pace was too fast.",
        "Everything was rushed, I couldn't take proper notes.",
        "The concepts were going too fast for beginners.",
    ],
    "Slow Teaching": [
        "The session moved very slowly and I lost interest.",
        "The pace was too slow, we could have covered more.",
        "The trainer was dragging through basic concepts.",
    ],
    "Poor Audio": [
        "The audio was very poor and I missed many points.",
        "I couldn't hear the trainer clearly due to mic issues.",
        "Sound quality was terrible, please fix the microphone.",
    ],
    "Internet Issue": [
        "My internet connection kept dropping during the session.",
        "The session buffered a lot due to network problems.",
        "WiFi issues made it impossible to follow the session properly.",
    ],
    "Less Practical Content": [
        "The session was too theoretical, need more practical exercises.",
        "Not enough hands-on examples were provided.",
        "More practical content and less theory would be better.",
        "We need more coding exercises and fewer slides.",
    ],
    "Assignment Difficulty": [
        "The assignment was way too difficult for what was taught.",
        "The homework was too hard and lacked proper guidance.",
        "The assignment complexity did not match the session content.",
    ],
    "Communication Problem": [
        "The trainer's explanations were hard to understand.",
        "Communication could be better, some terms were unclear.",
        "It was difficult to understand the accent at times.",
    ],
    "Lack of Interaction": [
        "The session had no interaction, it was just a monologue.",
        "There was no discussion and no chance to ask questions.",
        "Please make sessions more interactive with group activities.",
    ],
    "Project Explanation": [
        "The project requirements were not explained properly.",
        "I need more guidance on the project implementation.",
        "The project section was confusing and unclear.",
    ],
    "Session Duration": [
        "The session was too long and exhausting.",
        "Need more time for such complex topics.",
        "The session felt too short to cover everything properly.",
    ],
}

SUGGESTION_POOL = [
    "Please include more live projects.",
    "More practical sessions with coding exercises would help.",
    "Can we have interview preparation questions?",
    "Please provide recorded sessions for later review.",
    "More assignments for practice would be useful.",
    "Make the sessions more interactive with discussions.",
    "More real-world code examples would be very helpful.",
    "Please extend the session duration for complex topics.",
    "Slow down the explanation for difficult concepts.",
    "I would like to work on real-world projects.",
    "More project-based sessions would be useful.",
    "Please provide more demo and demonstration of tools.",
    "Extra assignments and homework would help with practice.",
    "Mock interviews would be a great addition.",
    "It would help if sessions were recorded for playback.",
    "More hands-on lab sessions please.",
    "Please include more question and answer segments.",
    "Longer sessions with breaks would be ideal.",
    "Please reduce the pace for complex topics.",
    "Can we get more code examples and live demos?",
]

TOPIC_REQUESTS_SINGLE = [
    "Machine Learning",
    "Power BI",
    "Advanced SQL",
    "Data Science",
    "Data Analytics",
    "Advanced Python",
    "React",
    "Node.js",
    "AWS",
    "Git and GitHub",
    "REST APIs",
    "Docker",
    "Django",
    "Flask",
    "Tableau",
    "Deep Learning",
    "Cyber Security",
    "MongoDB",
    "Kubernetes",
    "Excel",
]

TOPIC_REQUESTS_MULTI = [
    "Machine Learning, Power BI and Advanced SQL",
    "Data Science and Advanced Python",
    "React and Node.js",
    "AWS and Docker",
    "ML and Deep Learning",
    "Power BI, Tableau",
    "python, machine learning",
    "advanced sql, PowerBI",
    "Git and GitHub, REST APIs",
    "Django and Flask",
    "Data Analytics, Machine Learning",
    "Node.js, MongoDB",
    "I would like to learn Machine Learning, AWS and Advanced Python.",
    "Interested in cybersecurity and cloud computing",
    "React, nodejs, MongoDB",
]

TOPIC_REQUESTS_ALIAS = [
    "ML",
    "ml",
    "PowerBI",
    "power bi",
    "advanced sql",
    "SQL advanced",
    "nodejs",
    "node",
    "reactjs",
    "js",
    "k8s",
    "ai",
]

# Tanglish feedback
TANGLISH_LIKED = [
    "Session nalla irundhuchu, examples useful ah irundhuchu.",
    "Trainer romba nalla explain pannanga, doubts clear ah irundhuchu.",
    "Practical exercises romba helpful ah irundhuchu.",
    "Session super ah irundhuchu, nalla examples kuduthanga.",
    "Concept clear ah purinjuchu, trainer patience ah explain pannanga.",
]

TANGLISH_IMPROVE = [
    "Konjam fast ah explain pannanga, slow ah pannunga.",
    "Innum practical examples kudutha better ah irukum.",
    "Audio quality improve pannanum, clear ah kekala.",
    "Session konjam long ah irundhuchu, tired ah pochu.",
    "More projects kudutha useful ah irukum.",
]

TANGLISH_SUGGESTIONS = [
    "More projects kudutha useful ah irukum.",
    "Recorded sessions kudunga please.",
    "Innum more examples kudutha nallah irukum.",
    "Interview questions practice pannanum.",
    "Session duration konjam increase pannunga.",
]

# ═══════════════════════════════════════════════════════════════════════
# Intern Pool Generator
# ═══════════════════════════════════════════════════════════════════════

FIRST_NAMES = [
    "Arun", "Deepa", "Karthik", "Lavanya", "Mohan", "Nithya", "Pranav",
    "Revathi", "Sanjay", "Tanya", "Usha", "Venkat", "Yamini", "Ganesh",
    "Harini", "Isha", "Jayant", "Kavitha", "Lakshmi", "Manoj",
    "Naveen", "Oviya", "Pradeep", "Ramya", "Suresh", "Trisha",
    "Varun", "Divya", "Ezhil", "Fathima", "Girish", "Hema",
    "Ilango", "Janani", "Keerthi", "Logesh", "Madhu", "Naren",
    "Pavithra", "Ravi", "Saranya", "Tejas", "Uma", "Vinoth",
    "Ashwin", "Bhuvana", "Chitra", "Dinesh", "Eshwar", "Gayathri",
    "Hari", "Indira", "Jeevan", "Kiruthika", "Lokesh", "Meena",
    "Nisha", "Om", "Pooja", "Ragav", "Sneha", "Tarun",
]

LAST_NAMES = [
    "Rajan", "Selvam", "Krishnan", "Sundaram", "Balasubramanian",
    "Natarajan", "Venkatesh", "Murthy", "Iyer", "Pillai",
    "Reddy", "Naidu", "Sharma", "Gupta", "Patel",
    "Menon", "Nair", "Das", "Roy", "Singh",
    "Kumar", "Raj", "Devi", "Swamy", "Rao",
]


def generate_interns(rng: random.Random, count: int = 60) -> list[dict]:
    """Generate a pool of synthetic interns with stable metadata."""
    interns = []
    used_names = set()

    for i in range(1, count + 1):
        while True:
            first = rng.choice(FIRST_NAMES)
            last = rng.choice(LAST_NAMES)
            full_name = f"{first} {last}"
            if full_name not in used_names:
                used_names.add(full_name)
                break

        intern_id = f"VOI{i:03d}"
        email = f"{first.lower()}.{last.lower()}{i}@example.com"
        college = rng.choice(COLLEGES)
        batch = rng.choice(BATCHES)

        interns.append({
            "intern_name": full_name,
            "intern_id": intern_id,
            "email": email,
            "college": college,
            "batch": batch,
        })

    return interns


# ═══════════════════════════════════════════════════════════════════════
# Session Schedule Generator
# ═══════════════════════════════════════════════════════════════════════

def generate_session_catalog(rng: random.Random) -> list[dict]:
    """
    Build a catalog of (session_name, trainer_name, batch, session_date)
    entries spread across Jan–Jun 2026.
    """
    catalog: list[dict] = []
    all_dates = _generate_session_dates(rng)
    date_idx = 0

    for trainer, batches in TRAINER_BATCH_MAP.items():
        for batch in batches:
            sessions = BATCH_SESSIONS[batch]
            for session in sessions:
                if date_idx >= len(all_dates):
                    date_idx = 0
                session_date = all_dates[date_idx]
                date_idx += 1
                catalog.append({
                    "session_name": session,
                    "trainer_name": trainer,
                    "batch": batch,
                    "session_date": session_date,
                })

    # Shuffle to avoid monotonous ordering
    rng.shuffle(catalog)
    return catalog


def _generate_session_dates(rng: random.Random) -> list[datetime]:
    """Generate ~50 spread-out session dates within the date range."""
    dates = []
    current = DATE_START
    while current <= DATE_END:
        # Sessions on weekdays roughly every 3–5 days
        current += timedelta(days=rng.randint(3, 5))
        if current.weekday() < 5 and current <= DATE_END:
            dates.append(current)
    return sorted(dates)


# ═══════════════════════════════════════════════════════════════════════
# Feedback Record Generator
# ═══════════════════════════════════════════════════════════════════════

def _rating_from_profile(rng: random.Random, base: float, field: str,
                         strength: str | None, weakness: str | None) -> int:
    """Generate a realistic rating influenced by the trainer profile."""
    adjustment = 0.0

    # Boost if this is the trainer's strength area
    strength_map = {
        "communication": "communication_rating",
        "practical": "practical_examples_rating",
        "overall": "overall_satisfaction_rating",
    }
    if strength and strength_map.get(strength) == field:
        adjustment += rng.uniform(0.3, 0.8)

    # Apply weakness penalty to specific ratings
    if weakness == "speed_fast" and field == "doubt_clarification_rating":
        adjustment -= rng.uniform(0.3, 0.7)
    if weakness == "speed_slow" and field == "session_rating":
        adjustment -= rng.uniform(0.2, 0.5)
    if weakness == "interaction" and field == "communication_rating":
        adjustment -= rng.uniform(0.3, 0.6)

    # Normal noise
    noise = rng.gauss(0, 0.6)
    raw = base + adjustment + noise
    return max(1, min(5, round(raw)))


def _sentiment_tier(ratings: dict) -> str:
    """Determine sentiment tier from average of all ratings."""
    avg = sum(ratings.values()) / len(ratings)
    if avg >= 4.0:
        return "positive"
    elif avg >= 2.8:
        return "neutral"
    else:
        return "negative"


def generate_feedback_record(
    rng: random.Random,
    intern: dict,
    session_entry: dict,
    tanglish: bool = False,
) -> dict:
    """Generate a single realistic feedback record."""
    trainer = session_entry["trainer_name"]
    profile = TRAINERS[trainer]
    base = profile["base_rating"]
    strength = profile["strength"]
    weakness = profile["weakness"]

    rating_fields = [
        "trainer_rating", "session_rating", "practical_examples_rating",
        "communication_rating", "doubt_clarification_rating",
        "overall_satisfaction_rating",
    ]
    ratings = {
        f: _rating_from_profile(rng, base, f, strength, weakness)
        for f in rating_fields
    }

    tier = _sentiment_tier(ratings)

    # Timestamp: session_date + 0–3 days, random hour
    sd = session_entry["session_date"]
    ts = sd + timedelta(
        days=rng.randint(0, 3),
        hours=rng.randint(9, 21),
        minutes=rng.randint(0, 59),
    )

    # Text fields
    if tanglish:
        liked = rng.choice(TANGLISH_LIKED)
        improve = rng.choice(TANGLISH_IMPROVE)
        suggestion = rng.choice(TANGLISH_SUGGESTIONS) if rng.random() < 0.7 else ""
    elif tier == "positive":
        liked = rng.choice(POSITIVE_LIKED)
        improve = rng.choice(MIXED_IMPROVE) if rng.random() < 0.4 else ""
        suggestion = rng.choice(SUGGESTION_POOL) if rng.random() < 0.5 else ""
    elif tier == "neutral":
        liked = rng.choice(NEUTRAL_LIKED) if rng.random() < 0.6 else rng.choice(POSITIVE_LIKED)
        improve = rng.choice(MIXED_IMPROVE) if rng.random() < 0.5 else rng.choice(NEGATIVE_IMPROVE)
        suggestion = rng.choice(SUGGESTION_POOL) if rng.random() < 0.6 else ""
    else:  # negative
        liked = rng.choice(NEUTRAL_LIKED) if rng.random() < 0.3 else ""
        # Pick complaint-aligned improvement text
        comp_cat = _pick_complaint_categories(rng, weakness)
        improve_parts = []
        for cat in comp_cat:
            improve_parts.append(rng.choice(COMPLAINT_FEEDBACK[cat]))
        improve = " ".join(improve_parts) if improve_parts else rng.choice(NEGATIVE_IMPROVE)
        suggestion = rng.choice(SUGGESTION_POOL) if rng.random() < 0.7 else ""

    # Topic requests
    topic = _generate_topic_request(rng)

    # Boolean fields
    avg_r = sum(ratings.values()) / len(ratings)
    understandable = "Yes" if avg_r >= 2.5 or rng.random() < 0.8 else "No"
    attend_again = "Yes" if avg_r >= 3.0 or rng.random() < 0.7 else "No"

    record = {
        "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
        "intern_name": intern["intern_name"],
        "intern_id": intern["intern_id"],
        "email": intern["email"],
        "college": intern["college"],
        "batch": intern["batch"],
        "session_name": session_entry["session_name"],
        "trainer_name": trainer,
        "session_date": sd.strftime("%Y-%m-%d"),
        **ratings,
        "session_understandable": understandable,
        "would_attend_again": attend_again,
        "what_liked_most": liked,
        "what_could_be_improved": improve,
        "suggestions": suggestion,
        "topics_to_learn_next": topic,
    }
    return record


def _pick_complaint_categories(rng: random.Random, weakness: str | None) -> list[str]:
    """Pick 1–2 complaint categories, biased by trainer weakness."""
    cats = list(COMPLAINT_FEEDBACK.keys())
    # Bias toward weakness-related categories
    weakness_cat_map = {
        "speed_fast": "Fast Teaching",
        "speed_slow": "Slow Teaching",
        "interaction": "Lack of Interaction",
    }
    picked = []
    if weakness and weakness_cat_map.get(weakness):
        if rng.random() < 0.6:
            picked.append(weakness_cat_map[weakness])

    # Add 1–2 more random categories
    remaining = [c for c in cats if c not in picked]
    n_extra = rng.choice([0, 1, 1, 1, 2])
    picked.extend(rng.sample(remaining, min(n_extra, len(remaining))))
    return picked[:3]  # cap at 3


def _generate_topic_request(rng: random.Random) -> str:
    """Generate a topic request string (single, multi, alias, or empty)."""
    roll = rng.random()
    if roll < 0.15:
        return ""  # no topic
    elif roll < 0.45:
        return rng.choice(TOPIC_REQUESTS_SINGLE)
    elif roll < 0.75:
        return rng.choice(TOPIC_REQUESTS_MULTI)
    else:
        # Mix of aliases and proper names
        n = rng.randint(1, 3)
        items = rng.sample(TOPIC_REQUESTS_ALIAS + TOPIC_REQUESTS_SINGLE, n)
        return ", ".join(items)


# ═══════════════════════════════════════════════════════════════════════
# Anomaly Injection
# ═══════════════════════════════════════════════════════════════════════

def inject_controlled_anomalies(
    rng: random.Random, records: list[dict]
) -> dict[str, list[int]]:
    """
    Inject documented anomalies into the dataset.
    Returns a manifest of which row indices were affected and how.
    """
    manifest: dict[str, list[int]] = {
        "duplicates": [],
        "missing_optional": [],
        "invalid_ratings": [],
        "inconsistent_boolean": [],
        "excessive_spaces": [],
        "emoji_records": [],
        "mixed_case": [],
        "punctuation_heavy": [],
    }

    total = len(records)

    # ── Duplicates: copy existing records ────────────────────────────
    dup_indices = rng.sample(range(total), N_DUPLICATES)
    for idx in dup_indices:
        dup = dict(records[idx])
        records.append(dup)
        manifest["duplicates"].append(len(records) - 1)

    # ── Missing optional text fields ─────────────────────────────────
    opt_fields = ["what_liked_most", "what_could_be_improved", "suggestions", "topics_to_learn_next"]
    for _ in range(N_MISSING_OPTIONAL):
        idx = rng.randint(0, total - 1)
        field = rng.choice(opt_fields)
        records[idx][field] = ""
        manifest["missing_optional"].append(idx)

    # ── Invalid rating values ────────────────────────────────────────
    rating_fields = [
        "trainer_rating", "session_rating", "practical_examples_rating",
        "communication_rating", "doubt_clarification_rating",
        "overall_satisfaction_rating",
    ]
    for _ in range(N_INVALID_RATINGS):
        idx = rng.randint(0, total - 1)
        field = rng.choice(rating_fields)
        records[idx][field] = rng.choice([0, 6, -1, "N/A"])
        manifest["invalid_ratings"].append(idx)

    # ── Inconsistent Yes/No values ───────────────────────────────────
    bool_fields = ["session_understandable", "would_attend_again"]
    weird_bools = ["yes", "YES", "y", "N", "Maybe", "na"]
    for _ in range(N_INCONSISTENT_BOOLEAN):
        idx = rng.randint(0, total - 1)
        field = rng.choice(bool_fields)
        records[idx][field] = rng.choice(weird_bools)
        manifest["inconsistent_boolean"].append(idx)

    # ── Excessive spaces ─────────────────────────────────────────────
    for _ in range(N_EXCESSIVE_SPACES):
        idx = rng.randint(0, total - 1)
        field = rng.choice(["what_liked_most", "what_could_be_improved"])
        original = records[idx][field]
        if original:
            words = original.split()
            records[idx][field] = "   ".join(words) + "   "
        manifest["excessive_spaces"].append(idx)

    # ── Emoji records ────────────────────────────────────────────────
    emoji_texts = [
        "Great session!!! 😊😊 Very helpful 👍",
        "Loved it!! 🔥🔥🔥 Best session ever 🎉",
    ]
    for i in range(N_EMOJI_RECORDS):
        idx = rng.randint(0, total - 1)
        records[idx]["what_liked_most"] = emoji_texts[i % len(emoji_texts)]
        manifest["emoji_records"].append(idx)

    # ── Mixed capitalization ─────────────────────────────────────────
    mixed_texts = [
        "tHe SesSiOn WaS gOoD bUt NeEdS iMpRoVeMeNt",
        "VERY GOOD SESSION LOVED THE PRACTICAL EXAMPLES",
    ]
    for i in range(N_MIXED_CASE):
        idx = rng.randint(0, total - 1)
        records[idx]["what_liked_most"] = mixed_texts[i % len(mixed_texts)]
        manifest["mixed_case"].append(idx)

    # ── Punctuation-heavy text ───────────────────────────────────────
    punct_texts = [
        "The session was good... but... needs improvement!!! Really???",
        "Amazing!!! Wonderful!!! Fantastic session!!!!! Please continue...",
    ]
    for i in range(N_PUNCTUATION_HEAVY):
        idx = rng.randint(0, total - 1)
        records[idx]["what_could_be_improved"] = punct_texts[i % len(punct_texts)]
        manifest["punctuation_heavy"].append(idx)

    return manifest


# ═══════════════════════════════════════════════════════════════════════
# Validation
# ═══════════════════════════════════════════════════════════════════════

def validate_generated_dataset(records: list[dict]) -> dict:
    """Run basic sanity checks on the generated dataset."""
    import pandas as pd

    df = pd.DataFrame(records)
    results = {
        "total_rows": len(df),
        "columns": list(df.columns),
        "column_count": len(df.columns),
        "columns_match_config": set(df.columns) == set(REQUIRED_COLUMNS),
        "missing_columns": sorted(set(REQUIRED_COLUMNS) - set(df.columns)),
        "extra_columns": sorted(set(df.columns) - set(REQUIRED_COLUMNS)),
        "batches": sorted(df["batch"].unique().tolist()),
        "trainers": sorted(df["trainer_name"].unique().tolist()),
        "sessions": sorted(df["session_name"].unique().tolist()),
        "intern_count": df["intern_id"].nunique(),
        "has_positive_feedback": (df["what_liked_most"].str.len() > 0).sum() > 0,
        "has_negative_feedback": (df["what_could_be_improved"].str.len() > 0).sum() > 0,
        "has_suggestions": (df["suggestions"].str.len() > 0).sum() > 0,
        "has_topic_requests": (df["topics_to_learn_next"].str.len() > 0).sum() > 0,
    }

    # Rating distribution
    for col in ["trainer_rating", "session_rating", "overall_satisfaction_rating"]:
        valid_ratings = pd.to_numeric(df[col], errors="coerce").dropna()
        results[f"{col}_mean"] = round(valid_ratings.mean(), 2)
        results[f"{col}_min"] = valid_ratings.min()
        results[f"{col}_max"] = valid_ratings.max()

    return results


# ═══════════════════════════════════════════════════════════════════════
# Dataset Save
# ═══════════════════════════════════════════════════════════════════════

def save_dataset(records: list[dict], path: Path) -> None:
    """Write records to CSV using the canonical column order."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=REQUIRED_COLUMNS)
        writer.writeheader()
        writer.writerows(records)
    print(f"  [OK] CSV saved: {path}  ({len(records)} rows)")


# ═══════════════════════════════════════════════════════════════════════
# Manifest Generator
# ═══════════════════════════════════════════════════════════════════════

def generate_manifest(
    records: list[dict],
    anomaly_manifest: dict[str, list[int]],
    n_tanglish: int,
    path: Path,
) -> None:
    """Write a human-readable data-quality manifest."""
    import pandas as pd

    df = pd.DataFrame(records)
    total = len(df)
    valid = total - len(anomaly_manifest.get("duplicates", []))

    trainers = sorted(df["trainer_name"].unique())
    sessions = sorted(df["session_name"].unique())
    batches = sorted(df["batch"].unique())

    lines = [
        "# Voice of Interns™ — Sample Data Manifest\n",
        "**This dataset is fully synthetic and contains no real personal information.**\n",
        "## Summary\n",
        f"| Attribute | Value |",
        f"|-----------|-------|",
        f"| Random Seed | {RANDOM_SEED} |",
        f"| Total Records | {total} |",
        f"| Valid Records | {valid} |",
        f"| Intentional Duplicates | {len(anomaly_manifest.get('duplicates', []))} |",
        f"| Invalid Ratings | {len(anomaly_manifest.get('invalid_ratings', []))} |",
        f"| Missing Optional Values | {len(anomaly_manifest.get('missing_optional', []))} |",
        f"| Inconsistent Booleans | {len(anomaly_manifest.get('inconsistent_boolean', []))} |",
        f"| Excessive Spaces | {len(anomaly_manifest.get('excessive_spaces', []))} |",
        f"| Emoji Records | {len(anomaly_manifest.get('emoji_records', []))} |",
        f"| Mixed Capitalization | {len(anomaly_manifest.get('mixed_case', []))} |",
        f"| Punctuation Heavy | {len(anomaly_manifest.get('punctuation_heavy', []))} |",
        f"| Tanglish Records | {n_tanglish} |",
        f"| Date Range | {DATE_START.strftime('%Y-%m-%d')} to {DATE_END.strftime('%Y-%m-%d')} |",
        f"| Unique Interns | {df['intern_id'].nunique()} |",
        "",
        "## Trainers\n",
        *[f"- {t}" for t in trainers],
        "",
        "## Sessions\n",
        *[f"- {s}" for s in sessions],
        "",
        "## Batches\n",
        *[f"- {b}" for b in batches],
        "",
        "## Anomaly Row Indices\n",
        "These are 0-based row indices in the CSV (excluding header).\n",
    ]

    for kind, indices in anomaly_manifest.items():
        lines.append(f"- **{kind}**: {indices}")

    lines.append("")
    lines.append("---")
    lines.append(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"  [OK] Manifest saved: {path}")


# ═══════════════════════════════════════════════════════════════════════
# Main Orchestrator
# ═══════════════════════════════════════════════════════════════════════

def main() -> None:
    print("=" * 60)
    print("  Voice of Interns - Sample Data Generator")
    print("=" * 60)

    rng = random.Random(RANDOM_SEED)

    # Step 1: Generate intern pool
    print("\n[1/7] Generating intern pool ...")
    interns = generate_interns(rng, count=60)
    print(f"  -> {len(interns)} synthetic interns created")

    # Step 2: Generate session catalog
    print("[2/7] Generating session catalog ...")
    catalog = generate_session_catalog(rng)
    print(f"  -> {len(catalog)} session entries created")

    # Step 3: Generate valid feedback records
    print("[3/7] Generating feedback records ...")
    records: list[dict] = []
    tanglish_count = 0
    target_tanglish = 12

    for i in range(TARGET_VALID_RECORDS):
        intern = rng.choice(interns)
        # Pick a session that matches the intern's batch
        matching = [s for s in catalog if s["batch"] == intern["batch"]]
        if not matching:
            matching = catalog  # fallback
        session_entry = rng.choice(matching)

        use_tanglish = tanglish_count < target_tanglish and rng.random() < 0.08
        if i >= TARGET_VALID_RECORDS - (target_tanglish - tanglish_count):
            # Force remaining tanglish near the end
            use_tanglish = tanglish_count < target_tanglish

        record = generate_feedback_record(rng, intern, session_entry, tanglish=use_tanglish)
        records.append(record)
        if use_tanglish:
            tanglish_count += 1

    print(f"  -> {len(records)} feedback records generated")
    print(f"  -> {tanglish_count} Tanglish records included")

    # Step 4: Inject anomalies
    print("[4/7] Injecting controlled anomalies ...")
    anomaly_manifest = inject_controlled_anomalies(rng, records)
    for kind, indices in anomaly_manifest.items():
        if indices:
            print(f"  -> {kind}: {len(indices)} records")
    print(f"  -> Total records after anomalies: {len(records)}")

    # Step 5: Save CSV
    print("[5/7] Saving dataset ...")
    save_dataset(records, OUTPUT_CSV)

    # Step 6: Generate manifest
    print("[6/7] Generating manifest ...")
    generate_manifest(records, anomaly_manifest, tanglish_count, MANIFEST_PATH)

    # Step 7: Validate
    print("[7/7] Validating generated dataset ...")
    validation = validate_generated_dataset(records)
    print(f"\n{'-' * 50}")
    print("  VALIDATION RESULTS")
    print(f"{'-' * 50}")
    print(f"  Total rows          : {validation['total_rows']}")
    print(f"  Total columns       : {validation['column_count']}")
    print(f"  Columns match config: {validation['columns_match_config']}")
    if validation["missing_columns"]:
        print(f"  [!] Missing columns : {validation['missing_columns']}")
    if validation["extra_columns"]:
        print(f"  [!] Extra columns   : {validation['extra_columns']}")
    print(f"  Unique interns      : {validation['intern_count']}")
    print(f"  Batches             : {validation['batches']}")
    print(f"  Trainers            : {validation['trainers']}")
    print(f"  Sessions            : {len(validation['sessions'])} unique")
    print(f"  Has positive text   : {validation['has_positive_feedback']}")
    print(f"  Has negative text   : {validation['has_negative_feedback']}")
    print(f"  Has suggestions     : {validation['has_suggestions']}")
    print(f"  Has topic requests  : {validation['has_topic_requests']}")
    for col in ["trainer_rating", "session_rating", "overall_satisfaction_rating"]:
        print(f"  {col}: mean={validation[f'{col}_mean']} "
              f"min={validation[f'{col}_min']} max={validation[f'{col}_max']}")
    print(f"{'-' * 50}")
    print("\n[OK] Phase 2 data generation complete!\n")


if __name__ == "__main__":
    main()

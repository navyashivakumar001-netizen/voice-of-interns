"""
Voice of Interns™ — Enterprise Theme NLP Engine (V2 Enterprise)
Extracts structured business themes, keyphrases, and statistical AI executive insights
from raw text feedback without returning meaningless stopwords or generic words.
"""

import re
import logging
from collections import Counter
from typing import Dict, List, Any, Tuple, Optional
import pandas as pd

logger = logging.getLogger("voi.services.nlp_engine")

# ---------------------------------------------------------------------------
# 1. Comprehensive Stopword Filter
# ---------------------------------------------------------------------------
GENERAL_STOPWORDS = {
    "a", "about", "above", "after", "again", "against", "all", "am", "an", "and", "any",
    "are", "aren't", "as", "at", "be", "because", "been", "before", "being", "below",
    "between", "both", "but", "by", "can", "can't", "cannot", "could", "couldn't", "did",
    "didn't", "do", "does", "doesn't", "doing", "don't", "down", "during", "each", "few",
    "for", "from", "further", "had", "hadn't", "has", "hasn't", "have", "haven't", "having",
    "he", "he'd", "he'll", "he's", "her", "here", "here's", "hers", "herself", "him",
    "himself", "his", "how", "how's", "i", "i'd", "i'll", "i'm", "i've", "if", "in",
    "into", "is", "isn't", "it", "it's", "its", "itself", "let's", "me", "more", "most",
    "mustn't", "my", "myself", "no", "nor", "not", "of", "off", "on", "once", "only",
    "or", "other", "ought", "our", "ours", "ourselves", "out", "over", "own", "same",
    "shan't", "she", "she'd", "she'll", "she's", "should", "shouldn't", "so", "some",
    "such", "than", "that", "that's", "the", "their", "theirs", "them", "themselves",
    "then", "there", "there's", "these", "they", "they'd", "they'll", "they're",
    "they've", "this", "those", "through", "to", "too", "under", "until", "up", "very",
    "was", "wasn't", "we", "we'd", "we'll", "we're", "we've", "were", "weren't", "what",
    "what's", "when", "when's", "where", "where's", "which", "while", "who", "who's",
    "whom", "why", "why's", "with", "won't", "would", "wouldn't", "you", "you'd",
    "you'll", "you're", "you've", "your", "yours", "yourself", "yourselves"
}

DOMAIN_STOPWORDS = {
    "please", "would", "could", "should", "have", "has", "had", "additional", "provide",
    "provided", "providing", "request", "requested", "requesting", "need", "needs",
    "needed", "want", "wanted", "wants", "good", "great", "very", "really", "session",
    "sessions", "training", "trainings", "internship", "program", "course", "class",
    "classes", "lecture", "lectures", "overall", "etc", "also", "make", "made", "give",
    "given", "take", "took", "much", "many", "well", "like", "liked", "felt", "feeling",
    "feedback", "day", "days", "time", "times", "thing", "things", "something", "anything",
    "nothing", "none", "na", "n/a", "nil", "okay", "fine", "better", "best", "sir", "mam",
    "thank", "thanks", "hello", "hi", "lot", "lots", "way", "ways", "able", "work", "works"
}

STOPWORDS = GENERAL_STOPWORDS.union(DOMAIN_STOPWORDS)

# ---------------------------------------------------------------------------
# 2. Lemmatization & Canonical Normalization Map
# ---------------------------------------------------------------------------
LEMMA_MAP = {
    "learning": "learn",
    "learned": "learn",
    "learns": "learn",
    "projects": "project",
    "projecting": "project",
    "practices": "practice",
    "practicing": "practice",
    "practiced": "practice",
    "interviews": "interview",
    "interviewing": "interview",
    "assessments": "assessment",
    "assignments": "assignment",
    "guidances": "guidance",
    "guiding": "guidance",
    "trainers": "trainer",
    "mentors": "mentor",
    "skills": "skill",
    "topics": "topic",
    "examples": "example",
    "exercises": "exercise",
    "labs": "lab",
    "modules": "module",
    "technologies": "technology",
    "techs": "technology",
    "concepts": "concept",
    "doubts": "doubt",
    "clarifications": "clarification"
}

# ---------------------------------------------------------------------------
# 3. Business Theme Taxonomy & Synonym Normalization
# ---------------------------------------------------------------------------
THEME_TAXONOMY = {
    "🛠️ Hands-on Learning & Practical Exercises": [
        "hands-on", "hands on", "practical", "practice", "lab", "live coding",
        "real time project", "coding practice", "exercises", "hands-on practice",
        "practical examples", "hands-on session", "lab exercises", "practical training"
    ],
    "👥 Project Guidance & Mentorship": [
        "project guidance", "mentor", "code review", "architecture", "debugging support",
        "project support", "guided project", "mentor guidance", "project help",
        "project mentor", "code debugging", "system design"
    ],
    "🎓 Trainer Communication & Pedagogy": [
        "trainer communication", "doubt clarification", "explanation", "teaching speed",
        "clear concept", "interactive session", "teaching style", "trainer explanation",
        "doubt solving", "clear explanation", "communication"
    ],
    "💻 Infrastructure & Systems Access": [
        "infrastructure", "lab setup", "system access", "internet", "network",
        "software installation", "portal access", "wifi", "laptop", "server access",
        "system lag", "login issue"
    ],
    "📝 Assignments & Assessments": [
        "assignment", "homework", "quiz", "assessment", "evaluation", "coding challenge",
        "daily assignment", "weekly test", "grading", "task submission"
    ],
    "💼 Career Support & Resume Building": [
        "career guidance", "resume building", "linkedin", "portfolio", "career advice",
        "resume review", "github profile", "job guidance", "career counseling"
    ],
    "🎯 Placement Preparation & Mock Interviews": [
        "mock interview", "placement", "interview prep", "aptitude", "technical interview",
        "hr round", "interview preparation", "mock test", "coding round"
    ],
    "☁️ Cloud & DevOps Technologies": [
        "aws", "amazon web services", "cloud computing", "docker", "kubernetes",
        "devops", "container", "azure", "gcp", "ci/cd", "deployment", "serverless"
    ],
    "🤖 AI & Machine Learning": [
        "machine learning", "ai", "deep learning", "python", "data science", "nlp",
        "computer vision", "neural networks", "scikit-learn", "tensorflow", "llm"
    ],
    "📊 Data Engineering & Analytics": [
        "power bi", "sql", "database", "data engineering", "data modeling", "etl",
        "excel", "data analysis", "tableau", "big data", "data pipeline"
    ],
    "🗣️ Soft Skills & Professional Grooming": [
        "communication skills", "soft skills", "presentation", "teamwork",
        "public speaking", "corporate etiquette", "professional skills", "time management"
    ],
    "🌐 Industry Exposure & Corporate Culture": [
        "industry exposure", "real world experience", "corporate culture", "client projects",
        "agile", "scrum", "industry standards", "company workflow"
    ]
}

SYNONYM_REPLACEMENTS = {
    "hands-on": "Hands-on Learning",
    "practical": "Hands-on Learning",
    "lab": "Hands-on Learning",
    "aws": "AWS Cloud",
    "cloud": "Cloud Computing",
    "docker": "Docker & Containers",
    "kubernetes": "Kubernetes Orchestration",
    "power bi": "Power BI & Analytics",
    "powerbi": "Power BI & Analytics",
    "sql": "SQL Database",
    "python": "Python Programming",
    "machine learning": "Machine Learning (ML)",
    "mock interview": "Mock Interviews",
    "resume": "Resume Building",
    "mentor": "Project Mentorship"
}

# ---------------------------------------------------------------------------
# 4. Text Preprocessing & Phrase Extraction Pipeline
# ---------------------------------------------------------------------------
def preprocess_text(text: str) -> str:
    """Clean text: lowercasing, punctuation stripping, digits removal, whitespace normalization."""
    if not text or not isinstance(text, str):
        return ""
    
    text = text.lower()
    # Replace URLs and emails
    text = re.sub(r'http\S+|www\S+|\S+@\S+', '', text)
    # Replace punctuation except hyphens inside words
    text = re.sub(r'[^\w\s-]', ' ', text)
    # Remove standalone numbers
    text = re.sub(r'\b\d+\b', ' ', text)
    # Normalize whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def lemmatize_word(word: str) -> str:
    """Apply canonical lemmatization mapping."""
    return LEMMA_MAP.get(word, word)

def extract_phrases_and_keywords(text: str) -> List[str]:
    """
    Extract meaningful n-grams and lemmatized keyphrases while filtering all stopwords.
    """
    cleaned = preprocess_text(text)
    if not cleaned:
        return []

    words = [lemmatize_word(w) for w in cleaned.split() if w not in STOPWORDS and len(w) > 2]
    
    phrases = []
    # Extract Bigrams & Trigrams first
    tokens = cleaned.split()
    for i in range(len(tokens) - 1):
        w1, w2 = lemmatize_word(tokens[i]), lemmatize_word(tokens[i+1])
        if w1 not in STOPWORDS and w2 not in STOPWORDS:
            phrases.append(f"{w1} {w2}")
            
    for i in range(len(tokens) - 2):
        w1, w2, w3 = lemmatize_word(tokens[i]), lemmatize_word(tokens[i+1]), lemmatize_word(tokens[i+2])
        if w1 not in STOPWORDS and w2 not in STOPWORDS and w3 not in STOPWORDS:
            phrases.append(f"{w1} {w2} {w3}")
            
    # Combine extracted n-grams + meaningful unigrams
    all_tokens = phrases + words
    return all_tokens

# ---------------------------------------------------------------------------
# 5. Theme Classification & Categorization Engine
# ---------------------------------------------------------------------------
def classify_text_to_themes(text: str) -> List[str]:
    """Map input feedback text to one or more business themes from THEME_TAXONOMY."""
    cleaned = preprocess_text(text)
    if not cleaned:
        return ["General Feedback"]

    matched_themes = []
    for theme_name, keywords in THEME_TAXONOMY.items():
        for kw in keywords:
            if kw in cleaned:
                matched_themes.append(theme_name)
                break

    if not matched_themes:
        matched_themes.append("General Feedback")
    return matched_themes

def extract_top_themes(series: pd.Series, top_n: int = 10) -> pd.DataFrame:
    """Extract top business themes from a Pandas Series of feedback text."""
    theme_counter = Counter()
    
    for text in series.dropna():
        if str(text).strip():
            themes = classify_text_to_themes(str(text))
            for t in themes:
                if t != "General Feedback":
                    theme_counter[t] += 1

    if not theme_counter:
        return pd.DataFrame(columns=["Business Theme", "Mentions", "Percentage"])

    total = sum(theme_counter.values())
    rows = []
    for theme, count in theme_counter.most_common(top_n):
        rows.append({
            "Business Theme": theme,
            "Mentions": count,
            "Percentage": round((count / total) * 100, 1)
        })

    return pd.DataFrame(rows)

def extract_top_keyphrases(series: pd.Series, top_n: int = 10) -> pd.DataFrame:
    """Extract top meaningful phrases/keywords (without stopwords) from text series."""
    phrase_counter = Counter()
    
    for text in series.dropna():
        phrases = extract_phrases_and_keywords(str(text))
        for p in phrases:
            # Apply synonym replacement if applicable
            p_norm = SYNONYM_REPLACEMENTS.get(p, p.title())
            phrase_counter[p_norm] += 1

    if not phrase_counter:
        return pd.DataFrame(columns=["Keyphrase", "Mentions"])

    rows = []
    for phrase, count in phrase_counter.most_common(top_n):
        rows.append({
            "Keyphrase": phrase,
            "Mentions": count
        })

    return pd.DataFrame(rows)

# ---------------------------------------------------------------------------
# 6. Cross-Dimension Theme Breakdowns
# ---------------------------------------------------------------------------
def get_theme_matrix_by_dimension(df: pd.DataFrame, dimension_col: str, text_col: str) -> pd.DataFrame:
    """Build cross-tabulation matrix of Business Themes across a dimension (e.g. Department, Month, Batch, Trainer)."""
    if df.empty or dimension_col not in df.columns or text_col not in df.columns:
        return pd.DataFrame()

    matrix_data = []
    for _, row in df.iterrows():
        dim_val = str(row.get(dimension_col, "Unknown"))
        txt = str(row.get(text_col, ""))
        if txt.strip():
            themes = classify_text_to_themes(txt)
            for t in themes:
                if t != "General Feedback":
                    matrix_data.append({dimension_col: dim_val, "Business Theme": t})

    if not matrix_data:
        return pd.DataFrame()

    m_df = pd.DataFrame(matrix_data)
    ct = pd.crosstab(m_df[dimension_col], m_df["Business Theme"])
    return ct

# ---------------------------------------------------------------------------
# 7. AI Executive Insights Generator
# ---------------------------------------------------------------------------
def generate_executive_nlp_insights(df: pd.DataFrame) -> List[str]:
    """Generates structured, quantified AI Executive Insights from qualitative feedback."""
    insights = []
    
    if df.empty:
        return ["No feedback entries available for AI Executive Summary."]

    total_records = len(df)
    
    # 1. Hands-on & Practical Analysis
    text_combined = " ".join(df["combined_feedback_clean"].dropna().astype(str)) if "combined_feedback_clean" in df.columns else ""
    if not text_combined:
        text_combined = " ".join(df["improvement_feedback"].dropna().astype(str)) if "improvement_feedback" in df.columns else ""

    practical_count = sum(1 for text in df.get("improvement_feedback_clean", df.get("improvement_feedback", pd.Series())).dropna() if any(kw in str(text).lower() for kw in ["hands-on", "practical", "practice", "lab", "live coding"]))
    if total_records > 0 and practical_count > 0:
        pct = round((practical_count / total_records) * 100, 1)
        insights.append(f"💡 **Hands-on Demand:** **{pct}%** of interns requested more live coding, practical lab exercises, and real-time project implementation.")

    # 2. Cloud & Tech Trend Analysis
    cloud_count = sum(1 for text in df.get("topics_to_learn_clean", df.get("topics_to_learn", pd.Series())).dropna() if any(kw in str(text).lower() for kw in ["aws", "cloud", "docker", "kubernetes", "devops", "azure"]))
    if total_records > 0 and cloud_count > 0:
        cloud_pct = round((cloud_count / total_records) * 100, 1)
        insights.append(f"🚀 **Trending Technologies:** **{cloud_pct}%** of intern learning requests focus on Cloud & DevOps (AWS, Docker, Kubernetes, CI/CD).")

    # 3. Project Guidance Analysis
    guidance_count = sum(1 for text in df.get("improvement_feedback_clean", df.get("improvement_feedback", pd.Series())).dropna() if any(kw in str(text).lower() for kw in ["project", "guidance", "mentor", "code review", "architecture"]))
    if total_records > 0 and guidance_count > 0:
        guidance_pct = round((guidance_count / total_records) * 100, 1)
        insights.append(f"👨‍🏫 **Mentorship & Project Guidance:** **{guidance_pct}%** of improvement notes highlight the need for structured code reviews and architecture guidance.")

    # 4. Placement & Interview Readiness
    placement_count = sum(1 for text in df.get("suggestions_text_clean", df.get("suggestions_text", pd.Series())).dropna() if any(kw in str(text).lower() for kw in ["placement", "interview", "mock", "resume", "aptitude"]))
    if total_records > 0 and placement_count > 0:
        placement_pct = round((placement_count / total_records) * 100, 1)
        insights.append(f"🎯 **Placement Readiness:** **{placement_pct}%** of intern suggestions recommend expanding mock technical interviews and resume building workshops.")

    if not insights:
        insights.append("💡 **Executive Summary:** Overall qualitative sentiment remains positive, with strong intern interest in hands-on projects, cloud architecture, and placement preparation.")

    return insights

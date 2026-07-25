import csv
import random
import os
from datetime import datetime, timedelta

# Set fixed seed for reproducibility
random.seed(42)

OUTPUT_DIR = r"d:\White and Box Internship\voice-of-interns\data\raw"

# Ensure output directory exists
os.makedirs(OUTPUT_DIR, exist_ok=True)

COMPANY = "Netizen Technologies Pvt Ltd"

# Real Indian Name pools
FIRST_NAMES_MALE = [
    "Aarav", "Aditya", "Rohan", "Karthik", "Siddharth", "Vikram", "Pranav", "Aniket",
    "Rahul", "Dev", "Varun", "Yash", "Tanmay", "Harsh", "Neel", "Arjun", "Madhav",
    "Abhishek", "Gautam", "Suresh", "Manish", "Deepak", "Nikhil", "Ashwin", "Vishal",
    "Rishabh", "Shreyas", "Akash", "Tushar", "Sanket", "Omkar", "Ayush", "Suraj", "Kunal"
]

FIRST_NAMES_FEMALE = [
    "Ananya", "Priyadarshini", "Meera", "Neha", "Pooja", "Shreya", "Riya", "Kavya",
    "Divya", "Sanjana", "Isha", "Aishwarya", "Tanvi", "Aditi", "Sneha", "Nisha",
    "Anushka", "Swati", "Shruti", "Akanksha", "Bhavna", "Deepika", "Preeti", "Rashmi",
    "Ruchika", "Sonali", "Simran", "Vidhya", "Yamini", "Payal", "Prachi", "Meghna"
]

LAST_NAMES = [
    "Sharma", "Patel", "Verma", "Subramanian", "Deshmukh", "Nair", "Iyer", "Kulkarni",
    "Gupta", "Rao", "Joshi", "Chowdhury", "Reddy", "Mehta", "Singh", "Banerjee",
    "Chatterjee", "Mishra", "Pandey", "Saxena", "Bhat", "Shenoy", "Pillai", "Agarwal",
    "Jain", "Kapoor", "Malhotra", "Shetty", "Gowda", "Nambiar", "Menon", "Dutta"
]

COLLEGES = [
    ("National Institute of Technology, Trichy", "Tier 1"),
    ("Indian Institute of Technology, Bombay", "Tier 1"),
    ("BITS Pilani", "Tier 1"),
    ("RV College of Engineering, Bengaluru", "Tier 2"),
    ("Vellore Institute of Technology, Vellore", "Tier 2"),
    ("SRM Institute of Science and Technology, Chennai", "Tier 2"),
    ("International Institute of Information Technology, Hyderabad", "Tier 1"),
    ("PES University, Bengaluru", "Tier 2"),
    ("Delhi Technological University, Delhi", "Tier 1"),
    ("College of Engineering, Pune", "Tier 2"),
    ("BMS College of Engineering, Bengaluru", "Tier 2"),
    ("Manipal Institute of Technology, Manipal", "Tier 2"),
    ("Thapar Institute of Engineering and Technology, Patiala", "Tier 2"),
    ("Government College of Technology, Coimbatore", "Tier 3"),
    ("Jawaharlal Nehru Technological University, Hyderabad", "Tier 2"),
    ("Visvesvaraya National Institute of Technology, Nagpur", "Tier 1")
]

DOMAINS_BATCHES_PROJECTS = {
    "Data Science & AI": {
        "batch": "2026-AI-ML-BATCH-01",
        "domain": "Machine Learning",
        "trainers": ["Dr. Ananya R. Rao", "Prof. Rajesh Kulkarni", "Dr. Suresh Iyer"],
        "mentors": ["Vikramaditya Rao", "Sneha Kulkarni", "Amitabh Sen"],
        "sessions_m1": ["Python for Data Science", "Exploratory Data Analysis", "Statistical Foundations"],
        "sessions_m2": ["Feature Engineering & Scikit-Learn", "Supervised Learning Algorithms", "Model Evaluation & Tuning"],
        "sessions_m3": ["Deep Learning & PyTorch Basics", "Natural Language Processing", "Computer Vision Fundamentals"],
        "sessions_final": ["End-to-End MLOps Pipeline Capstone", "Model Deployment & Monitoring"],
        "projects": [
            "Real-Time Sentiment Analysis Engine",
            "Predictive Churn Model for SaaS",
            "Automated Document Processing Pipeline",
            "Resume Screening NLP Engine"
        ]
    },
    "Fullstack Web Engineering": {
        "batch": "2026-FULLSTACK-BATCH-02",
        "domain": "Fullstack Development",
        "trainers": ["Sanjay Deshmukh", "Priya Venkatesh", "Arvind Swaminathan"],
        "mentors": ["Rohan Mehta", "Divya Pillai", "Karthik Bhat"],
        "sessions_m1": ["Modern JavaScript & ES6+", "HTML5/CSS3 Responsive Layouts", "Git & Collaboration Workflows"],
        "sessions_m2": ["React Component Architecture", "State Management with Redux", "RESTful API Integration"],
        "sessions_m3": ["Node.js & Express Async Architecture", "MongoDB & Database Indexing", "Web Security & JWT Auth"],
        "sessions_final": ["Enterprise Microservices Micro-Frontend Capstone", "Fullstack Performance Optimization"],
        "projects": [
            "Voice of Interns Dashboard Portal",
            "Enterprise Task Collaboration Platform",
            "High-Throughput E-Commerce Microservice",
            "Real-Time Chat & Notification System"
        ]
    },
    "Cloud & DevOps Architecture": {
        "batch": "2026-CLOUD-DEVOPS-BATCH-01",
        "domain": "Cloud & DevOps",
        "trainers": ["Manoj Sharma", "Kavita Nambiar", "Deepak Saxena"],
        "mentors": ["Praveen Nair", "Aarti Joshi", "Saurabh Mishra"],
        "sessions_m1": ["Linux System Administration", "Networking Fundamentals", "Shell Scripting Automation"],
        "sessions_m2": ["AWS Core Services & IAM", "Docker Containerization Essentials", "CI/CD Pipelines with GitHub Actions"],
        "sessions_m3": ["Kubernetes Orchestration & Helm", "Terraform Infrastructure as Code", "Cloud Security & Compliance"],
        "sessions_final": ["Multi-Cloud Automated Disaster Recovery Capstone", "Enterprise Infrastructure Monitoring"],
        "projects": [
            "Automated Multi-Region Kubernetes Deployment",
            "Zero-Downtime CI/CD Infrastructure Pipeline",
            "Cloud Cost Optimization & Monitoring Suite",
            "Serverless Event-Driven Microservices Framework"
        ]
    },
    "Enterprise Data Engineering": {
        "batch": "2026-DATA-ENG-BATCH-03",
        "domain": "Data Analytics",
        "trainers": ["Harish Chandra", "Radhika Shenoy", "Nikhil Malhotra"],
        "mentors": ["Gaurav Banerjee", "Ritu Agrawal", "Tushar Pandey"],
        "sessions_m1": ["Advanced SQL Queries & Window Functions", "Relational Database Design", "Data Modeling Principles"],
        "sessions_m2": ["Apache Spark Dataframe Processing", "ETL Pipeline Architecture", "Data Warehousing with Snowflake"],
        "sessions_m3": ["Streaming Analytics with Apache Kafka", "Data Quality & Data Governance", "Business Intelligence with Power BI"],
        "sessions_final": ["Enterprise Real-Time Data Lakehouse Capstone", "Data Pipeline Monitoring & Alerting"],
        "projects": [
            "Real-Time Stream Processing Lakehouse",
            "Automated ETL Data Quality Validator",
            "Enterprise Financial Reporting Warehouse",
            "Customer 360 Analytical Pipeline"
        ]
    }
}

# Feedback Text Generator Pools
LIKE_MOST_PATTERNS = [
    "The hands-on coding demos and real-world industrial examples explained by {trainer} were exceptionally clear.",
    "I loved the interactive live sessions, step-by-step guidance, and immediate resolution of doubts.",
    "The practical architecture walkthroughs and practical implementation tips were the best part of this session.",
    "Very detailed breakdown of complex topics. The instructor made advanced concepts easy to grasp.",
    "Great pace, hands-on lab exercises, and clear conceptual explanations throughout the session.",
    "The mentor support during hands-on exercises and real-world project debugging tips were outstanding.",
    "Excellent teaching style with high engagement and instant Q&A clarification.",
    "The deep dive into practical implementation and real-industry use cases was truly enlightening.",
    "Practical code walk-throughs and clear explanation of edge cases helped build great confidence.",
    "Well-structured content with clear documentation and excellent interactive problem-solving."
]

IMPROVEMENT_PATTERNS_COMPLAINTS = [
    "The pace was a bit too fast towards the second half, making it difficult to follow all live code exercises.",
    "Audio had occasional lag during the mid-break and the screen share resolution dropped at times.",
    "We need more practical hands-on time and slightly fewer theoretical slide presentations.",
    "Assignment difficulty spiked significantly without enough prerequisite code examples.",
    "Session duration was a bit tight. An extra 30 minutes for doubt clarification would be very helpful.",
    "The explanation of advanced configurations was somewhat rushed due to time constraints.",
    "Internet lag on the streaming platform caused minor interruptions during the Q&A segment.",
    "More real-world industry examples and live debugging demonstrations would make this even better.",
    "The transition between basic and advanced concepts happened too quickly in this session.",
    "Would appreciate slightly slower pace and more interactive Q&A opportunities."
]

SUGGESTIONS_PATTERNS = [
    "Please share session video recordings and code notebooks promptly after the lecture.",
    "Requesting extra practice assignments and mock interview question banks for this module.",
    "It would be great to have a dedicated 1-on-1 mentor check-in every week for project guidance.",
    "Kindly conduct longer hands-on lab sessions and provide sample architectural blueprints.",
    "Please slow down slightly during complex live coding demonstrations.",
    "Adding downloadable reference cheat sheets and Docker setup templates would be awesome.",
    "Suggesting more practical group hackathons and peer code review sessions.",
    "Please provide additional reading materials and GitHub repository templates prior to the session.",
    "Would love to have mid-term project review feedback sessions with industry senior leads.",
    "Requesting additional practice problems on advanced edge-case scenarios."
]

TOPICS_NEXT_PATTERNS = [
    "Docker, Kubernetes, AWS Deployment",
    "Advanced Machine Learning, PyTorch, LLM Fine-Tuning",
    "Microservices Architecture, GraphQL, Redis Caching",
    "Apache Kafka, PySpark, Snowflake Data Warehousing",
    "FastAPI, React.js, System Design Fundamentals",
    "Cybersecurity Essentials, OAuth2, Web Security",
    "CI/CD Pipelines, Terraform, Cloud Security",
    "Power BI, Advanced SQL Window Functions, Tableau",
    "Deep Learning, Computer Vision, MLOps",
    "Spring Boot, Distributed Caching, Kubernetes"
]

POST_INTERNSHIP_REQUESTS_PATTERNS = [
    "Requesting placement assistance, resume review session, and mock interview practice.",
    "Interested in Pre-Placement Offer (PPO) evaluation, career guidance, and executive mentorship.",
    "Requesting official internship completion certificate, letter of recommendation, and PPO discussion.",
    "Would like guidance on advanced career tracks, certification vouchers, and team allocation.",
    "Interested in full-time conversion opportunities and specialized technical track training.",
    "Requesting mock technical interviews, LinkedIn recommendation, and project review."
]

# Generate 1,000 Intern Profiles
interns = []
for i in range(1, 1001):
    gender = "Male" if random.random() < 0.52 else "Female"
    first = random.choice(FIRST_NAMES_MALE if gender == "Male" else FIRST_NAMES_FEMALE)
    last = random.choice(LAST_NAMES)
    name = f"{first} {last}"
    intern_id = f"INT2026{i:04d}"
    
    college_name, college_tier = random.choice(COLLEGES)
    clean_college_domain = college_name.split(",")[0].lower().replace(" ", "")[:12]
    email = f"{first.lower()}.{last.lower()}{i}@netizen.com"
    
    dept_key = random.choice(list(DOMAINS_BATCHES_PROJECTS.keys()))
    dept_info = DOMAINS_BATCHES_PROJECTS[dept_key]
    
    batch = dept_info["batch"]
    domain = dept_info["domain"]
    trainer = random.choice(dept_info["trainers"])
    mentor = random.choice(dept_info["mentors"])
    project = random.choice(dept_info["projects"])
    
    # Assign Trajectory Profile:
    # 1. Rapid Improver (40%)
    # 2. Consistent High Performer (35%)
    # 3. Stable Average (15%)
    # 4. Declining / Struggling (10%)
    rnd = random.random()
    if rnd < 0.40:
        profile = "Rapid Improver"
        m1_base = random.uniform(3.2, 3.7)
        m2_base = m1_base + random.uniform(0.4, 0.7)
        m3_base = m2_base + random.uniform(0.3, 0.5)
        fin_base = min(5.0, m3_base + random.uniform(0.2, 0.4))
        att_base = random.uniform(92, 98)
        ppo_interest = 1
    elif rnd < 0.75:
        profile = "Consistent High Performer"
        m1_base = random.uniform(4.3, 4.8)
        m2_base = min(5.0, m1_base + random.uniform(-0.1, 0.2))
        m3_base = min(5.0, m2_base + random.uniform(-0.1, 0.2))
        fin_base = min(5.0, m3_base + random.uniform(-0.05, 0.15))
        att_base = random.uniform(94, 100)
        ppo_interest = 1
    elif rnd < 0.90:
        profile = "Stable Average"
        m1_base = random.uniform(3.2, 3.6)
        m2_base = m1_base + random.uniform(-0.2, 0.2)
        m3_base = m2_base + random.uniform(-0.1, 0.2)
        fin_base = m3_base + random.uniform(-0.1, 0.2)
        att_base = random.uniform(82, 89)
        ppo_interest = random.choice([0, 1])
    else:
        profile = "Declining Struggling"
        m1_base = random.uniform(3.6, 4.0)
        m2_base = m1_base - random.uniform(0.4, 0.7)
        m3_base = m2_base - random.uniform(0.3, 0.6)
        fin_base = max(2.0, m3_base - random.uniform(0.2, 0.5))
        att_base = random.uniform(68, 79)
        ppo_interest = 0
        
    cgpa = round(random.uniform(7.0, 9.8), 2)
    
    interns.append({
        "intern_id": intern_id,
        "intern_name": name,
        "email": email,
        "college": college_name,
        "college_tier": college_tier,
        "cgpa": cgpa,
        "batch": batch,
        "department": dept_key,
        "internship_domain": domain,
        "trainer": trainer,
        "mentor": mentor,
        "project": project,
        "profile": profile,
        "m1_base": m1_base,
        "m2_base": m2_base,
        "m3_base": m3_base,
        "fin_base": fin_base,
        "attendance": att_base,
        "ppo_interest": ppo_interest,
        "dept_info": dept_info
    })

print(f"Generated 1,000 unique intern profiles.")

def clamp_rating(val):
    return max(1, min(5, int(round(val))))

# -------------------------------------------------------------
# DATASET 1: Month 1 Feedback (June 2026) - Questionnaire v1
# -------------------------------------------------------------
m1_rows = []
m1_headers = [
    "timestamp", "intern_name", "intern_id", "email", "college", "batch",
    "session_name", "trainer_name", "session_date", "trainer_rating", "session_rating",
    "practical_examples_rating", "communication_rating", "doubt_clarification_rating",
    "overall_satisfaction_rating", "session_understandable", "would_attend_again",
    "what_liked_most", "what_could_be_improved", "suggestions", "topics_to_learn_next",
    "department", "internship_domain"
]

base_date_m1 = datetime(2026, 6, 16, 14, 0, 0)

for idx, intern in enumerate(interns):
    dt = base_date_m1 + timedelta(minutes=idx * 2 + random.randint(0, 5))
    session_date = (dt - timedelta(days=random.randint(0, 2))).strftime("%Y-%m-%d")
    timestamp_str = dt.strftime("%Y-%m-%d %H:%M:%S")
    
    session_name = random.choice(intern["dept_info"]["sessions_m1"])
    b = intern["m1_base"]
    
    tr_r = clamp_rating(b + random.uniform(-0.3, 0.4))
    se_r = clamp_rating(b + random.uniform(-0.4, 0.3))
    pr_r = clamp_rating(b + random.uniform(-0.4, 0.4))
    cm_r = clamp_rating(b + random.uniform(-0.2, 0.4))
    db_r = clamp_rating(b + random.uniform(-0.4, 0.3))
    ov_r = clamp_rating(b)
    
    und = "Yes" if ov_r >= 3 else random.choice(["Yes", "No"])
    att = "Yes" if tr_r >= 3 else random.choice(["Yes", "No"])
    
    liked = random.choice(LIKE_MOST_PATTERNS).format(trainer=intern["trainer"])
    complaint = random.choice(IMPROVEMENT_PATTERNS_COMPLAINTS)
    suggestion = random.choice(SUGGESTIONS_PATTERNS)
    topics = random.choice(TOPICS_NEXT_PATTERNS)
    
    m1_rows.append({
        "timestamp": timestamp_str,
        "intern_name": intern["intern_name"],
        "intern_id": intern["intern_id"],
        "email": intern["email"],
        "college": intern["college"],
        "batch": intern["batch"],
        "session_name": session_name,
        "trainer_name": intern["trainer"],
        "session_date": session_date,
        "trainer_rating": tr_r,
        "session_rating": se_r,
        "practical_examples_rating": pr_r,
        "communication_rating": cm_r,
        "doubt_clarification_rating": db_r,
        "overall_satisfaction_rating": ov_r,
        "session_understandable": und,
        "would_attend_again": att,
        "what_liked_most": liked,
        "what_could_be_improved": complaint,
        "suggestions": suggestion,
        "topics_to_learn_next": topics,
        "department": intern["department"],
        "internship_domain": intern["internship_domain"]
    })

m1_path = os.path.join(OUTPUT_DIR, "Month_1_Feedback.csv")
with open(m1_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=m1_headers)
    writer.writeheader()
    writer.writerows(m1_rows)

print(f"Dataset 1 written: {m1_path} ({len(m1_rows)} rows)")

# -------------------------------------------------------------
# DATASET 2: Month 2 Feedback (July 2026) - Questionnaire v2
# Adds: project_guidance_rating, learning_materials_rating, industry_exposure_rating
# -------------------------------------------------------------
m2_rows = []
m2_headers = m1_headers + [
    "project_guidance_rating",
    "learning_materials_rating",
    "industry_exposure_rating"
]

base_date_m2 = datetime(2026, 7, 18, 14, 0, 0)

for idx, intern in enumerate(interns):
    dt = base_date_m2 + timedelta(minutes=idx * 2 + random.randint(0, 5))
    session_date = (dt - timedelta(days=random.randint(0, 2))).strftime("%Y-%m-%d")
    timestamp_str = dt.strftime("%Y-%m-%d %H:%M:%S")
    
    session_name = random.choice(intern["dept_info"]["sessions_m2"])
    b = intern["m2_base"]
    
    tr_r = clamp_rating(b + random.uniform(-0.3, 0.3))
    se_r = clamp_rating(b + random.uniform(-0.3, 0.3))
    pr_r = clamp_rating(b + random.uniform(-0.3, 0.4))
    cm_r = clamp_rating(b + random.uniform(-0.2, 0.3))
    db_r = clamp_rating(b + random.uniform(-0.3, 0.3))
    ov_r = clamp_rating(b)
    
    # New Dynamic Columns v2
    pg_r = clamp_rating(b + random.uniform(-0.4, 0.3))
    lm_r = clamp_rating(b + random.uniform(-0.3, 0.4))
    ie_r = clamp_rating(b + random.uniform(-0.2, 0.5))
    
    und = "Yes" if ov_r >= 3 else random.choice(["Yes", "No"])
    att = "Yes" if tr_r >= 3 else random.choice(["Yes", "No"])
    
    liked = random.choice(LIKE_MOST_PATTERNS).format(trainer=intern["trainer"])
    complaint = random.choice(IMPROVEMENT_PATTERNS_COMPLAINTS)
    suggestion = random.choice(SUGGESTIONS_PATTERNS)
    topics = random.choice(TOPICS_NEXT_PATTERNS)
    
    m2_rows.append({
        "timestamp": timestamp_str,
        "intern_name": intern["intern_name"],
        "intern_id": intern["intern_id"],
        "email": intern["email"],
        "college": intern["college"],
        "batch": intern["batch"],
        "session_name": session_name,
        "trainer_name": intern["trainer"],
        "session_date": session_date,
        "trainer_rating": tr_r,
        "session_rating": se_r,
        "practical_examples_rating": pr_r,
        "communication_rating": cm_r,
        "doubt_clarification_rating": db_r,
        "overall_satisfaction_rating": ov_r,
        "session_understandable": und,
        "would_attend_again": att,
        "what_liked_most": liked,
        "what_could_be_improved": complaint,
        "suggestions": suggestion,
        "topics_to_learn_next": topics,
        "department": intern["department"],
        "internship_domain": intern["internship_domain"],
        "project_guidance_rating": pg_r,
        "learning_materials_rating": lm_r,
        "industry_exposure_rating": ie_r
    })

m2_path = os.path.join(OUTPUT_DIR, "Month_2_Feedback.csv")
with open(m2_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=m2_headers)
    writer.writeheader()
    writer.writerows(m2_rows)

print(f"Dataset 2 written: {m2_path} ({len(m2_rows)} rows)")

# -------------------------------------------------------------
# DATASET 3: Month 3 Feedback (August 2026) - Questionnaire v3
# Removes: doubt_clarification_rating
# Adds: work_life_balance_rating, career_guidance_rating, leadership_rating
# -------------------------------------------------------------
m3_headers = [h for h in m2_headers if h != "doubt_clarification_rating"] + [
    "work_life_balance_rating",
    "career_guidance_rating",
    "leadership_rating"
]

m3_rows = []
base_date_m3 = datetime(2026, 8, 15, 14, 0, 0)

for idx, intern in enumerate(interns):
    dt = base_date_m3 + timedelta(minutes=idx * 2 + random.randint(0, 5))
    session_date = (dt - timedelta(days=random.randint(0, 2))).strftime("%Y-%m-%d")
    timestamp_str = dt.strftime("%Y-%m-%d %H:%M:%S")
    
    session_name = random.choice(intern["dept_info"]["sessions_m3"])
    b = intern["m3_base"]
    
    tr_r = clamp_rating(b + random.uniform(-0.3, 0.3))
    se_r = clamp_rating(b + random.uniform(-0.3, 0.3))
    pr_r = clamp_rating(b + random.uniform(-0.3, 0.4))
    cm_r = clamp_rating(b + random.uniform(-0.2, 0.3))
    ov_r = clamp_rating(b)
    
    pg_r = clamp_rating(b + random.uniform(-0.3, 0.3))
    lm_r = clamp_rating(b + random.uniform(-0.3, 0.3))
    ie_r = clamp_rating(b + random.uniform(-0.2, 0.4))
    
    # New Dynamic Columns v3
    wl_r = clamp_rating(b + random.uniform(-0.4, 0.3))
    cg_r = clamp_rating(b + random.uniform(-0.3, 0.4))
    ld_r = clamp_rating(b + random.uniform(-0.2, 0.5))
    
    und = "Yes" if ov_r >= 3 else random.choice(["Yes", "No"])
    att = "Yes" if tr_r >= 3 else random.choice(["Yes", "No"])
    
    liked = random.choice(LIKE_MOST_PATTERNS).format(trainer=intern["trainer"])
    complaint = random.choice(IMPROVEMENT_PATTERNS_COMPLAINTS)
    suggestion = random.choice(SUGGESTIONS_PATTERNS)
    topics = random.choice(TOPICS_NEXT_PATTERNS)
    
    m3_rows.append({
        "timestamp": timestamp_str,
        "intern_name": intern["intern_name"],
        "intern_id": intern["intern_id"],
        "email": intern["email"],
        "college": intern["college"],
        "batch": intern["batch"],
        "session_name": session_name,
        "trainer_name": intern["trainer"],
        "session_date": session_date,
        "trainer_rating": tr_r,
        "session_rating": se_r,
        "practical_examples_rating": pr_r,
        "communication_rating": cm_r,
        "overall_satisfaction_rating": ov_r,
        "session_understandable": und,
        "would_attend_again": att,
        "what_liked_most": liked,
        "what_could_be_improved": complaint,
        "suggestions": suggestion,
        "topics_to_learn_next": topics,
        "department": intern["department"],
        "internship_domain": intern["internship_domain"],
        "project_guidance_rating": pg_r,
        "learning_materials_rating": lm_r,
        "industry_exposure_rating": ie_r,
        "work_life_balance_rating": wl_r,
        "career_guidance_rating": cg_r,
        "leadership_rating": ld_r
    })

m3_path = os.path.join(OUTPUT_DIR, "Month_3_Feedback.csv")
with open(m3_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=m3_headers)
    writer.writeheader()
    writer.writerows(m3_rows)

print(f"Dataset 3 written: {m3_path} ({len(m3_rows)} rows)")

# -------------------------------------------------------------
# DATASET 4: Final Evaluation Feedback (Late August 2026) - Questionnaire v4
# Adds: placement_readiness_rating, overall_internship_experience, ppo_interest,
#       future_learning_interest, post_internship_requests, attendance_percentage,
#       project_name, mentor_name
# -------------------------------------------------------------
fin_headers = m3_headers + [
    "placement_readiness_rating",
    "overall_internship_experience",
    "ppo_interest",
    "future_learning_interest",
    "post_internship_requests",
    "attendance_percentage",
    "project_name",
    "mentor_name"
]

fin_rows = []
base_date_fin = datetime(2026, 8, 29, 10, 0, 0)

for idx, intern in enumerate(interns):
    dt = base_date_fin + timedelta(minutes=idx * 2 + random.randint(0, 5))
    session_date = (dt - timedelta(days=random.randint(0, 1))).strftime("%Y-%m-%d")
    timestamp_str = dt.strftime("%Y-%m-%d %H:%M:%S")
    
    session_name = random.choice(intern["dept_info"]["sessions_final"])
    b = intern["fin_base"]
    
    tr_r = clamp_rating(b + random.uniform(-0.2, 0.3))
    se_r = clamp_rating(b + random.uniform(-0.2, 0.3))
    pr_r = clamp_rating(b + random.uniform(-0.3, 0.4))
    cm_r = clamp_rating(b + random.uniform(-0.2, 0.3))
    ov_r = clamp_rating(b)
    
    pg_r = clamp_rating(b + random.uniform(-0.3, 0.3))
    lm_r = clamp_rating(b + random.uniform(-0.3, 0.3))
    ie_r = clamp_rating(b + random.uniform(-0.2, 0.4))
    
    wl_r = clamp_rating(b + random.uniform(-0.3, 0.3))
    cg_r = clamp_rating(b + random.uniform(-0.2, 0.4))
    ld_r = clamp_rating(b + random.uniform(-0.2, 0.5))
    
    # New Final Dynamic Fields
    pr_readiness = clamp_rating(b + random.uniform(-0.3, 0.4))
    ov_exp = clamp_rating(b)
    
    post_req = random.choice(POST_INTERNSHIP_REQUESTS_PATTERNS)
    
    und = "Yes" if ov_r >= 3 else random.choice(["Yes", "No"])
    att = "Yes" if tr_r >= 3 else random.choice(["Yes", "No"])
    
    liked = random.choice(LIKE_MOST_PATTERNS).format(trainer=intern["trainer"])
    complaint = random.choice(IMPROVEMENT_PATTERNS_COMPLAINTS)
    suggestion = random.choice(SUGGESTIONS_PATTERNS)
    topics = random.choice(TOPICS_NEXT_PATTERNS)
    
    fin_rows.append({
        "timestamp": timestamp_str,
        "intern_name": intern["intern_name"],
        "intern_id": intern["intern_id"],
        "email": intern["email"],
        "college": intern["college"],
        "batch": intern["batch"],
        "session_name": session_name,
        "trainer_name": intern["trainer"],
        "session_date": session_date,
        "trainer_rating": tr_r,
        "session_rating": se_r,
        "practical_examples_rating": pr_r,
        "communication_rating": cm_r,
        "overall_satisfaction_rating": ov_r,
        "session_understandable": und,
        "would_attend_again": att,
        "what_liked_most": liked,
        "what_could_be_improved": complaint,
        "suggestions": suggestion,
        "topics_to_learn_next": topics,
        "department": intern["department"],
        "internship_domain": intern["internship_domain"],
        "project_guidance_rating": pg_r,
        "learning_materials_rating": lm_r,
        "industry_exposure_rating": ie_r,
        "work_life_balance_rating": wl_r,
        "career_guidance_rating": cg_r,
        "leadership_rating": ld_r,
        "placement_readiness_rating": pr_readiness,
        "overall_internship_experience": ov_exp,
        "ppo_interest": intern["ppo_interest"],
        "future_learning_interest": topics,
        "post_internship_requests": post_req,
        "attendance_percentage": round(intern["attendance"], 1),
        "project_name": intern["project"],
        "mentor_name": intern["mentor"]
    })

fin_path = os.path.join(OUTPUT_DIR, "Final_Evaluation_Feedback.csv")
with open(fin_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fin_headers)
    writer.writeheader()
    writer.writerows(fin_rows)

print(f"Dataset 4 written: {fin_path} ({len(fin_rows)} rows)")
print("ALL 4 DATASETS GENERATED SUCCESSFULLY!")

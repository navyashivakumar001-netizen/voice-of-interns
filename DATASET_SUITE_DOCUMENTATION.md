# Voice of Interns™ — Enterprise Dataset Suite Documentation (v2.0)

**Organization:** Netizen Technologies Pvt Ltd  
**Program:** Summer Internship 2026 (01 June 2026 – 31 August 2026 | 90 Days)  
**Target Cohort:** 1,000 Unique Tracked Interns (`INT20260001` – `INT20261000`)  
**Total Records:** 4,000 Feedback Submissions  
**Specification Compliance:** Dataset Specification Document (DSD v2.0)  

---

## 1. Enterprise Dataset Suite Summary

The Voice of Interns™ Enterprise Dataset Suite represents a real-world, longitudinal feedback collection cycle conducted by **Netizen Technologies Pvt Ltd** across 4 major technical tracks (*Data Science & AI, Fullstack Web Engineering, Cloud & DevOps Architecture, Enterprise Data Engineering*).

```
+-------------------------------------------------------------------------------------------------------------------------+
|                                             DATASET SUITE OVERVIEW MATRIX                                               |
+------------------------------+--------------------+---------------+-------------+---------------+-----------------------+
| Dataset File Name            | Questionnaire Ver. | Date Range    | Record Count| Total Columns | Primary Milestone Focus|
+------------------------------+--------------------+---------------+-------------+---------------+-----------------------+
| Month_1_Feedback.csv         | v1.0_M1            | Jun 15 - Jun 30| 1,000       | 23            | Orientation & Baseline|
| Month_2_Feedback.csv         | v2.0_M2            | Jul 15 - Jul 31| 1,000       | 26            | Core Project Execution|
| Month_3_Feedback.csv         | v3.0_M3            | Aug 10 - Aug 20| 1,000       | 28            | Advanced Capstone     |
| Final_Evaluation_Feedback.csv| v4.0_FINAL         | Aug 28 - Aug 31| 1,000       | 36            | Placement & Conversion|
+------------------------------+--------------------+---------------+-------------+---------------+-----------------------+
```

### 1.1 Physical File Locations
1. **Month 1 Dataset:** [Month_1_Feedback.csv](file:///d:/White%20and%20Box%20Internship/voice-of-interns/data/raw/Month_1_Feedback.csv) (582 KB)
2. **Month 2 Dataset:** [Month_2_Feedback.csv](file:///d:/White%20and%20Box%20Internship/voice-of-interns/data/raw/Month_2_Feedback.csv) (590 KB)
3. **Month 3 Dataset:** [Month_3_Feedback.csv](file:///d:/White%20and%20Box%20Internship/voice-of-interns/data/raw/Month_3_Feedback.csv) (596 KB)
4. **Final Evaluation Dataset:** [Final_Evaluation_Feedback.csv](file:///d:/White%20and%20Box%20Internship/voice-of-interns/data/raw/Final_Evaluation_Feedback.csv) (809 KB)

---

## 2. Questionnaire Evolution & Schema Drift Specification

To evaluate the platform's **metadata-driven dynamic schema capabilities**, each reporting period introduces questionnaire modifications, including question additions, dynamic metric introductions, and dynamic column deletions:

```
Month 1 (v1.0) ───────────────► Month 2 (v2.0) ───────────────► Month 3 (v3.0) ───────────────► Final Evaluation (v4.0)
[23 Columns]                    [26 Columns]                    [28 Columns]                    [36 Columns]
- 21 Core Canonical Fields      - Added Project Guidance        - REMOVED Doubt Clarification   - Added Placement Readiness
- Dept & Domain Context         - Added Learning Materials      - Added Work-Life Balance       - Added Overall Experience
                                - Added Industry Exposure       - Added Career Guidance         - Added PPO Interest (0/1)
                                                                - Added Leadership Rating       - Added Post-Internship Req.
                                                                                                - Added Attendance %
                                                                                                - Added Project & Mentor
```

### 2.1 Delta Breakdown by Reporting Period

* **Month 1 (`v1.0_M1`):** Establishes the 21 mandatory core canonical fields plus baseline departmental context.
* **Month 2 (`v2.0_M2` - Additions):**
  * `project_guidance_rating` (Rating 1-5) — Evaluates project mentor availability and technical support.
  * `learning_materials_rating` (Rating 1-5) — Evaluates documentation, code labs, and sandbox quality.
  * `industry_exposure_rating` (Rating 1-5) — Evaluates exposure to production enterprise standards.
* **Month 3 (`v3.0_M3` - Additions & Removals):**
  * **[REMOVED]** `doubt_clarification_rating` — Removed to test schema reconciliation and missing-column degradation.
  * **[NEW]** `work_life_balance_rating` (Rating 1-5) — Measures workload management during capstone sprints.
  * **[NEW]** `career_guidance_rating` (Rating 1-5) — Measures mentor career planning support.
  * **[NEW]** `leadership_rating` (Rating 1-5) — Evaluates intern self-perceived leadership growth.
* **Final Evaluation (`v4.0_FINAL` - Additions):**
  * `placement_readiness_rating` (Rating 1-5) — Self-assessed readiness for full-time industry roles.
  * `overall_internship_experience` (Rating 1-5) — Overall 90-day cumulative CSAT rating.
  * `ppo_interest` (Boolean `1` or `0`) — Expresses interest in receiving a Pre-Placement Offer.
  * `future_learning_interest` (Text) — Requested post-internship skill upgrades.
  * `post_internship_requests` (Text) — Requests for resume review, mock interviews, or certifications.
  * `attendance_percentage` (Float `0.0` - `100.0`) — Cumulative 90-day attendance score.
  * `project_name` (String) — Assigned capstone project.
  * `mentor_name` (String) — Primary corporate mentor.

---

## 3. Comprehensive Data Dictionary & Column Mapping

The master data dictionary details all 36 columns present across the dataset suite:

| Column Name | Canonical Name | Data Type | Version Introduced | Category | Description / Allowed Values |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `timestamp` | `timestamp` | Datetime | v1.0 | Core Mandatory | Response submission ISO timestamp (`YYYY-MM-DD HH:MM:SS`). |
| `intern_name` | `intern_name` | String | v1.0 | Core Mandatory | Full name of intern (Realistic Indian names). |
| `intern_id` | `intern_id` | String | v1.0 | Core Mandatory | Primary key (`INT20260001` - `INT20261000`). |
| `email` | `email` | String | v1.0 | Core Mandatory | Official corporate email address. |
| `college` | `college` | String | v1.0 | Core Mandatory | Sponsoring academic institution. |
| `batch` | `batch` | String | v1.0 | Core Mandatory | Training cohort code (e.g., `2026-AI-ML-BATCH-01`). |
| `session_name` | `session_name` | String | v1.0 | Core Mandatory | Specific module title. |
| `trainer_name` | `trainer_name` | String | v1.0 | Core Mandatory | Instructor name. |
| `session_date` | `session_date` | Date | v1.0 | Core Mandatory | Training session date (`YYYY-MM-DD`). |
| `trainer_rating` | `trainer_rating` | Rating | v1.0 | Core Mandatory | Instructor effectiveness rating (1-5). |
| `session_rating` | `session_rating` | Rating | v1.0 | Core Mandatory | Course quality rating (1-5). |
| `practical_examples_rating` | `practical_examples_rating` | Rating | v1.0 | Core Mandatory | Hands-on code example rating (1-5). |
| `communication_rating` | `communication_rating` | Rating | v1.0 | Core Mandatory | Delivery & audio clarity rating (1-5). |
| `doubt_clarification_rating`| `doubt_clarification_rating`| Rating | v1.0 (Removed v3) | Core Mandatory | Q&A responsiveness rating (1-5). |
| `overall_satisfaction_rating`| `overall_satisfaction_rating`| Rating | v1.0 | Core Mandatory | Overall session satisfaction rating (1-5). |
| `session_understandable` | `session_understandable` | Boolean | v1.0 | Core Mandatory | Comprehension binary flag (`Yes` / `No`). |
| `would_attend_again` | `would_attend_again` | Boolean | v1.0 | Core Mandatory | Instructor NPS advocacy flag (`Yes` / `No`). |
| `what_liked_most` | `what_liked_most` | Text | v1.0 | Qualitative NLP | Unstructured positive feedback. |
| `what_could_be_improved` | `what_could_be_improved` | Text | v1.0 | Qualitative NLP | Complaints & friction feedback. |
| `suggestions` | `suggestions` | Text | v1.0 | Qualitative NLP | Constructive program recommendations. |
| `topics_to_learn_next` | `topics_to_learn_next` | Text | v1.0 | Qualitative NLP | Requested technical topics. |
| `department` | `department` | String | v1.0 | Metadata | Corporate department unit. |
| `internship_domain` | `internship_domain` | String | v1.0 | Metadata | Technical track domain. |
| `project_guidance_rating` | `dynamic_rating_project_guidance` | Rating | v2.0 | Dynamic Metric | Project guidance quality rating (1-5). |
| `learning_materials_rating` | `dynamic_rating_learning_materials` | Rating | v2.0 | Dynamic Metric | Learning resources rating (1-5). |
| `industry_exposure_rating` | `dynamic_rating_industry_exposure` | Rating | v2.0 | Dynamic Metric | Industry standards exposure rating (1-5). |
| `work_life_balance_rating` | `dynamic_rating_work_life_balance` | Rating | v3.0 | Dynamic Metric | Workload balance rating (1-5). |
| `career_guidance_rating` | `dynamic_rating_career_guidance` | Rating | v3.0 | Dynamic Metric | Career planning rating (1-5). |
| `leadership_rating` | `dynamic_rating_leadership` | Rating | v3.0 | Dynamic Metric | Leadership development rating (1-5). |
| `placement_readiness_rating`| `dynamic_rating_placement_readiness`| Rating | v4.0 | Dynamic Metric | Job market readiness rating (1-5). |
| `overall_internship_experience`| `dynamic_rating_overall_experience`| Rating | v4.0 | Dynamic Metric | Final 90-day cumulative rating (1-5). |
| `ppo_interest` | `ppo_interest` | Boolean | v4.0 | Placement | Pre-Placement Offer interest (`1` / `0`). |
| `future_learning_interest` | `future_learning_interest` | Text | v4.0 | Placement NLP | Desired post-internship skills. |
| `post_internship_requests` | `post_internship_requests` | Text | v4.0 | Placement NLP | Requests for resume review, interviews, etc. |
| `attendance_percentage` | `attendance_percentage` | Float | v4.0 | Attendance | Cumulative attendance percentage (`0.0` - `100.0`). |
| `project_name` | `project_name` | String | v4.0 | Project | Assigned capstone project title. |
| `mentor_name` | `mentor_name` | String | v4.0 | Mentor | Corporate mentor full name. |

---

## 4. Longitudinal Intern Trajectories & Realism Modeling

To mirror true human performance distribution across a 90-day internship, the 1,000 interns were synthesized across 4 distinct behavioral profiles:

```
+-------------------------------------------------------------------------------------------------------------------------+
|                                           COHORT TRAJECTORY PROFILE DISTRIBUTION                                        |
+-------------------------------+---------------+-------------------+--------------------+--------------------------------+
| Profile                       | Share (% Count)| Month 1 Baseline  | Final Rating Range | Key Trajectory Attributes      |
+-------------------------------+---------------+-------------------+--------------------+--------------------------------+
| 1. Rapid Improvers            | 40% (400)     | 3.2 - 3.7         | 4.5 - 5.0          | Strong growth, high PPO interest|
| 2. Consistent High Performers | 35% (350)     | 4.3 - 4.8         | 4.6 - 5.0          | High satisfaction & attendance |
| 3. Stable Average Performers  | 15% (150)     | 3.2 - 3.6         | 3.2 - 3.7          | Constant rating, moderate PPO  |
| 4. Declining / Struggling     | 10% (100)     | 3.6 - 4.0         | 2.0 - 3.1          | Dropping attendance & CSAT     |
+-------------------------------+---------------+-------------------+--------------------+--------------------------------+
```

---

## 5. Platform Capability Unlock Matrix

Each dataset unlocks specific analytics, visualization, and AI pipeline features as the internship progresses:

```
+-------------------------------------------------------------------------------------------------------------------------+
|                                             PLATFORM CAPABILITY UNLOCK MATRIX                                            |
+------------------------------+------------------------------------+-----------------------------------------------------+
| Dataset File                 | Key Unlocked Capabilities           | Analytics & Testing Impact                          |
+------------------------------+------------------------------------+-----------------------------------------------------+
| Month_1_Feedback.csv         | Core CSAT, Trainer Dashboard,      | Tests baseline ETL, sentiment analysis, complaint   |
|                              | Initial Complaint Extraction       | classification, and topic recommendation engine.     |
+------------------------------+------------------------------------+-----------------------------------------------------+
| Month_2_Feedback.csv         | Project Guidance Radar,            | Tests dynamic schema detection for newly introduced |
|                              | Resource Satisfaction Cards        | metric columns without application deployment.       |
+------------------------------+------------------------------------+-----------------------------------------------------+
| Month_3_Feedback.csv         | Work-Life Balance Radar,           | Tests dynamic column deletion handling (graceful    |
|                              | Career & Leadership Analytics      | degradation) and cross-month trend alignment.       |
+------------------------------+------------------------------------+-----------------------------------------------------+
| Final_Evaluation_Feedback.csv| Placement Conversion Pipeline,     | Unlocks full longitudinal intern tracking, PPO      |
|                              | PPO Forecast, Attendance vs CSAT   | conversion dashboard, and executive final report.   |
+------------------------------+------------------------------------+-----------------------------------------------------+
```

---

**DOCUMENTATION COMPLETE & VERIFIED**  
*Voice of Interns™ Data Engineering & Testing Operations*

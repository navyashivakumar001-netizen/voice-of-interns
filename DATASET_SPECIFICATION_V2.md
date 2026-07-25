# Voice of Interns™ — Enterprise Dataset Specification Document (DSD v2.0)

**Document Status:** Frozen Enterprise Data Contract  
**Version:** 2.0.0  
**Effective Date:** July 25, 2026  
**Scope:** Ingestion Pipeline, Schema Detection, ETL Engine, Data Quality & Analytics Core  

---

## Executive Summary & System Overview

The **Voice of Interns™** Internship Feedback Analytics Platform processes CSV and Excel feedback submissions from enterprise client organizations. Because questionnaires evolve over time (e.g., adding/removing metrics, altering question wording, introducing new rating categories), the platform operates on a **metadata-driven data contract architecture**.

This document defines **Dataset Specification Document (DSD v2.0)**—the official, frozen contract between uploaded raw datasets and the downstream ingestion, validation, ETL, database, sentiment analytics, and reporting engines.

---

## SECTION 1: Dataset Categories

The Voice of Interns™ platform supports three tier-based dataset contracts to accommodate organizations ranging from simple training programs to enterprise-grade multi-department internships.

```
+-----------------------------------------------------------------------------------+
|                               DATASET TIER MATRIX                                 |
+----------------------+-----------------------+------------------------------------+
| Tier                 | Schema Scope          | Analytical Capabilities            |
+----------------------+-----------------------+------------------------------------+
| Standard Dataset     | 21 Mandatory Fields   | Core KPIs, Sentiment, Basic NLP    |
| Enhanced Dataset     | 21 Mand + 12 Optional | Multi-Batch, Attendance, Placement |
| Enterprise Dataset   | Full + Dynamic Schema | Schema-Evolution, Dynamic AI Metrics|
+----------------------+-----------------------+------------------------------------+
```

### 1.1 Standard Dataset
* **Purpose:** Serves basic feedback collection requirements for single sessions, workshops, or standardized training modules.
* **Supported Features:**
  * Basic Sentiment & NLP Analysis (Complaints, Suggestions, Next Topics).
  * Standard KPI Aggregations (Overall Satisfaction, Trainer Rating, Session Rating).
  * Single-session / batch filtering.
* **Required Metadata:**
  * `dataset_id`, `upload_timestamp`, `questionnaire_version_id`, `tenant_id`.
* **Limitations:**
  * No support for dynamic question extensions.
  * No longitudinal intern progression tracking (limited attendance and placement fields).
  * Fixed 5-point rating scales only.

### 1.2 Enhanced Dataset
* **Purpose:** Designed for structured multi-week or multi-month internship programs requiring intern tracking across cohorts, departments, and universities.
* **Supported Features:**
  * All Standard Dataset features.
  * Academic & Placement Analytics (CGPA, College Tier, PPO Interest, Skill Gaps).
  * Attendance & Engagement Correlations (Attendance % vs Satisfaction).
  * Cohort-level comparative analytics across departments and mentors.
* **Required Metadata:**
  * Standard Metadata + `department_id`, `batch_start_date`, `program_domain`.
* **Limitations:**
  * Dynamic columns must be explicitly registered prior to upload or mapped manually during schema reconciliation.

### 1.3 Enterprise Dataset
* **Purpose:** The ultimate metadata-driven contract for large-scale enterprise internships with evolving questionnaires, multi-tier organizational structures, and advanced AI analytics.
* **Supported Features:**
  * All Enhanced Dataset features.
  * **Dynamic Column Detection & Auto-Indexing:** Zero-code schema expansion for custom metrics (e.g., *Innovation Rating*, *Work-Life Balance*).
  * **Longitudinal Cohort Progression:** Mid-term vs. Final evaluation comparative analysis across changing questionnaires.
  * **Automated Data Quality Scoring & Quarantine:** Auto-quarantine of corrupt or failing records.
  * Enterprise AI/LLM readiness for custom open-ended questions.
* **Required Metadata:**
  * Enhanced Metadata + `schema_hash`, `tenant_custom_taxonomy_id`, `quality_threshold_profile`.
* **Limitations:**
  * Requires strict adherence to column naming standards or synonym dictionary matching for unassisted processing.

---

## SECTION 2: Mandatory Columns

All uploaded datasets **MUST** contain the following 21 canonical columns (or recognizable synonyms). Failure to provide any mandatory column will cause ingestion validation to fail or trigger fallback rules.

### 2.1 Column Definitions

#### 1. Timestamp (`timestamp`)
* **Canonical Name:** `timestamp`
* **Description:** ISO timestamp recording when the intern submitted the feedback response.
* **Data Type:** Datetime
* **Allowed Values:** Valid ISO-8601 strings or standard date-time formats (`YYYY-MM-DD HH:MM:SS`).
* **Validation Rules:** Must not be future-dated; must not be prior to company program start date.
* **Example:** `2026-07-25 14:30:00`
* **Relationships:** Drives timeline trendlines and reporting period aggregation.
* **Fallback Strategy:** Defaults to dataset upload timestamp if missing.
* **Business Purpose:** Establishes temporal sequence of feedback submissions.

#### 2. Intern Name (`intern_name`)
* **Canonical Name:** `intern_name`
* **Description:** Full legal or display name of the intern.
* **Data Type:** String
* **Allowed Values:** Alpha text including spaces, hyphens, and apostrophes. Length 2 to 100 characters.
* **Validation Rules:** Trimmed; stripped of special characters or numbers.
* **Example:** `Jane Doe`
* **Relationships:** Links to `email` and `intern_id`.
* **Fallback Strategy:** Set to `"Anonymous Intern"` if PII masking is enabled or missing.
* **Business Purpose:** Individual intern feedback tracking and operational follow-up.

#### 3. Intern ID (`intern_id`)
* **Canonical Name:** `intern_id`
* **Description:** Unique organizational identification number or code for the intern.
* **Data Type:** String
* **Allowed Values:** Alphanumeric identifier (`[A-Z0-9_-]+`).
* **Validation Rules:** Must match regex `^[A-Z0-9\-_]{3,30}$`. Uppercased during cleaning.
* **Example:** `INT-2026-8941`
* **Relationships:** Primary key reference for intern profile across longitudinal datasets.
* **Fallback Strategy:** Auto-generated composite ID (`INT-HASH(email)`).
* **Business Purpose:** Unique entity identification and longitudinal cross-dataset joining.

#### 4. Email (`email`)
* **Canonical Name:** `email`
* **Description:** Official email address of the intern.
* **Data Type:** String
* **Allowed Values:** Valid email format according to RFC 5322.
* **Validation Rules:** Lowercased, whitespace stripped, regex format validation.
* **Example:** `jane.doe@university.edu`
* **Relationships:** Primary identity verification key.
* **Fallback Strategy:** Quarantined if duplicate detection fails without valid email.
* **Business Purpose:** Verification, duplicate prevention, and automated communication.

#### 5. College (`college`)
* **Canonical Name:** `college`
* **Description:** Name of the educational institution or university attended by the intern.
* **Data Type:** Categorical / String
* **Allowed Values:** Text name of college or campus.
* **Validation Rules:** Cleaned whitespace; mapped to standardized college lookup table.
* **Example:** `National Institute of Technology`
* **Relationships:** Groups intern performance and satisfaction by academic sourcing partner.
* **Fallback Strategy:** `"Unspecified Institution"`.
* **Business Purpose:** Campus recruitment evaluation and partner university tiering.

#### 6. Batch (`batch`)
* **Canonical Name:** `batch`
* **Description:** Internship batch, cohort code, or training group identifier.
* **Data Type:** String
* **Allowed Values:** Cohort code (e.g., `2026-Q1-JAVA`, `BATCH-45`).
* **Validation Rules:** Standardized alphanumeric pattern.
* **Example:** `2026-SUMMER-AI`
* **Relationships:** Logical grouping for batch-level aggregated performance.
* **Fallback Strategy:** `"Default-Batch"`.
* **Business Purpose:** Batch-wise performance benchmarking and curriculum effectiveness analysis.

#### 7. Session Name (`session_name`)
* **Canonical Name:** `session_name`
* **Description:** Title or topic name of the specific training session delivered.
* **Data Type:** String
* **Allowed Values:** Descriptive title string (1 to 150 chars).
* **Validation Rules:** Whitespace normalized.
* **Example:** `Advanced Machine Learning Architectures`
* **Relationships:** Linked to `trainer_name` and `session_date`.
* **Fallback Strategy:** `"General Training Session"`.
* **Business Purpose:** Identifies specific module quality and curriculum strengths/weaknesses.

#### 8. Trainer Name (`trainer_name`)
* **Canonical Name:** `trainer_name`
* **Description:** Full name of the trainer or instructor conducting the session.
* **Data Type:** String
* **Allowed Values:** Alpha name string.
* **Validation Rules:** Normalized whitespace, title-cased.
* **Example:** `Dr. Robert Smith`
* **Relationships:** Key entity in Trainer Performance Dashboard.
* **Fallback Strategy:** `"Unassigned Trainer"`.
* **Business Purpose:** Instructor evaluation, trainer KPI scoring, and feedback attribution.

#### 9. Session Date (`session_date`)
* **Canonical Name:** `session_date`
* **Description:** Date on which the training session occurred.
* **Data Type:** Date
* **Allowed Values:** `YYYY-MM-DD`.
* **Validation Rules:** ISO date string validation. Must be `<= TODAY`.
* **Example:** `2026-07-24`
* **Relationships:** Links session feedback to timeline analytics.
* **Fallback Strategy:** Derived from `timestamp` if missing.
* **Business Purpose:** Tracks satisfaction trajectories over the internship timeline.

#### 10. Trainer Rating (`trainer_rating`)
* **Canonical Name:** `trainer_rating`
* **Description:** Numeric rating evaluating the overall effectiveness of the trainer.
* **Data Type:** Rating (Integer)
* **Allowed Values:** `1, 2, 3, 4, 5`
* **Validation Rules:** Integer clamp between 1 and 5. Non-numeric values rejected.
* **Example:** `5`
* **Relationships:** Core input for Trainer KPI calculations.
* **Fallback Strategy:** Excluded from mean calculation (null stored if invalid).
* **Business Purpose:** Measures instructor quality and delivery competence.

#### 11. Session Rating (`session_rating`)
* **Canonical Name:** `session_rating`
* **Description:** Numeric rating evaluating content quality and structure of the session.
* **Data Type:** Rating (Integer)
* **Allowed Values:** `1, 2, 3, 4, 5`
* **Validation Rules:** Integer clamp between 1 and 5.
* **Example:** `4`
* **Relationships:** Core input for Module Quality Index.
* **Fallback Strategy:** Null stored; excluded from session averages.
* **Business Purpose:** Assesses course curriculum quality.

#### 12. Practical Examples Rating (`practical_examples_rating`)
* **Canonical Name:** `practical_examples_rating`
* **Description:** Rating on the adequacy and clarity of practical/hands-on code examples.
* **Data Type:** Rating (Integer)
* **Allowed Values:** `1, 2, 3, 4, 5`
* **Validation Rules:** Integer clamp between 1 and 5.
* **Example:** `4`
* **Relationships:** Used in hands-on vs. theory balance analytics.
* **Fallback Strategy:** Null stored.
* **Business Purpose:** Detects theoretical vs. practical gap complaints.

#### 13. Communication Rating (`communication_rating`)
* **Canonical Name:** `communication_rating`
* **Description:** Rating of trainer's clarity, audio, language, and delivery style.
* **Data Type:** Rating (Integer)
* **Allowed Values:** `1, 2, 3, 4, 5`
* **Validation Rules:** Integer clamp between 1 and 5.
* **Example:** `5`
* **Relationships:** Correlates with Poor Audio & Fast Teaching complaints.
* **Fallback Strategy:** Null stored.
* **Business Purpose:** Evaluates instructor soft skills and delivery clarity.

#### 14. Doubt Clarification Rating (`doubt_clarification_rating`)
* **Canonical Name:** `doubt_clarification_rating`
* **Description:** Rating of trainer's responsiveness and efficacy in resolving intern questions.
* **Data Type:** Rating (Integer)
* **Allowed Values:** `1, 2, 3, 4, 5`
* **Validation Rules:** Integer clamp between 1 and 5.
* **Example:** `3`
* **Relationships:** Direct trigger for interactivity metrics.
* **Fallback Strategy:** Null stored.
* **Business Purpose:** Evaluates Q&A support and intern interaction depth.

#### 15. Overall Satisfaction Rating (`overall_satisfaction_rating`)
* **Canonical Name:** `overall_satisfaction_rating`
* **Description:** Composite or direct overall rating for the internship experience.
* **Data Type:** Rating (Integer)
* **Allowed Values:** `1, 2, 3, 4, 5`
* **Validation Rules:** Integer clamp between 1 and 5.
* **Example:** `4`
* **Relationships:** Primary Metric for Executive CSAT & NPS calculations.
* **Fallback Strategy:** Calculated as mean of other 5 ratings if omitted.
* **Business Purpose:** High-level platform CSAT reporting.

#### 16. Session Understandable (`session_understandable`)
* **Canonical Name:** `session_understandable`
* **Description:** Binary response indicating if the intern found the session easy to follow.
* **Data Type:** Boolean
* **Allowed Values:** `1` (Yes/True) or `0` (No/False).
* **Validation Rules:** Mapped from `Yes`, `No`, `True`, `False`, `1`, `0`.
* **Example:** `1`
* **Relationships:** Correlates with comprehension KPIs.
* **Fallback Strategy:** Set to `1` if session rating >= 4, else `0`.
* **Business Purpose:** Comprehension check metric.

#### 17. Would Attend Again (`would_attend_again`)
* **Canonical Name:** `would_attend_again`
* **Description:** Binary response indicating intern willingness to take future modules with trainer.
* **Data Type:** Boolean
* **Allowed Values:** `1` (Yes) or `0` (No).
* **Validation Rules:** Mapped from standard boolean strings.
* **Example:** `1`
* **Relationships:** Trainer Net Promoter Score (NPS) driver.
* **Fallback Strategy:** Derived from `trainer_rating >= 4`.
* **Business Purpose:** Trainer retention and student advocacy metric.

#### 18. What Liked Most (`what_liked_most`)
* **Canonical Name:** `what_liked_most`
* **Description:** Unstructured qualitative feedback detailing positive aspects of the session.
* **Data Type:** Text
* **Allowed Values:** Freeform text up to 2000 characters.
* **Validation Rules:** HTML stripped, whitespace normalized, lowercase clean version indexed.
* **Example:** `The live coding session on neural networks was extremely helpful.`
* **Relationships:** Input for Positive Sentiment & Praise Extraction.
* **Fallback Strategy:** Empty string `""`.
* **Business Purpose:** Identifies core curriculum strengths and highlights.

#### 19. What Could Be Improved (`what_could_be_improved`)
* **Canonical Name:** `what_could_be_improved`
* **Description:** Unstructured qualitative feedback detailing complaints, issues, or friction points.
* **Data Type:** Text
* **Allowed Values:** Freeform text up to 2000 characters.
* **Validation Rules:** HTML stripped, lowercased clean version for taxonomy match.
* **Example:** `Pace was too fast during the deployment section and mic had audio lag.`
* **Relationships:** Direct input for Complaint Taxonomy Engine (Fast Teaching, Audio, etc.).
* **Fallback Strategy:** Empty string `""`.
* **Business Purpose:** Drives friction detection and operational complaint resolution.

#### 20. Suggestions (`suggestions`)
* **Canonical Name:** `suggestions`
* **Description:** Intern recommendations for future improvements or additional resources.
* **Data Type:** Text
* **Allowed Values:** Freeform text up to 2000 characters.
* **Validation Rules:** Cleaned text string.
* **Example:** `Please provide video recordings and extra practice lab notebooks.`
* **Relationships:** Input for Suggestion Normalization Engine.
* **Fallback Strategy:** Empty string `""`.
* **Business Purpose:** Actionable program feature requests and resource allocation.

#### 21. Topics to Learn Next (`topics_to_learn_next`)
* **Canonical Name:** `topics_to_learn_next`
* **Description:** Comma-separated or freeform list of technical topics requested by interns.
* **Data Type:** Text
* **Allowed Values:** Freeform string containing topic names.
* **Validation Rules:** Parsed against Topic Alias Normalisation Map (`ml` -> `Machine Learning`).
* **Example:** `Docker, Kubernetes, AWS, PyTorch`
* **Relationships:** Drives Curriculum Demand Matrix & Topic Recommendation Engine.
* **Fallback Strategy:** Empty string `""`.
* **Business Purpose:** Future curriculum roadmap and demand forecasting.

---

## SECTION 3: Optional Columns

Optional columns provide deeper operational context. They are grouped into 13 functional domain categories:

```
+------------------------------------------------------------------------------------+
|                             OPTIONAL COLUMN CATEGORIES                             |
+----------------------+-----------------------+-------------------------------------+
| Category             | Sample Fields         | Domain Focus                        |
+----------------------+-----------------------+-------------------------------------+
| 1. Intern Info       | cgpa, gender, year    | Demographics & Academic Background  |
| 2. Internship Meta   | domain, mode, status  | Program Structure & Delivery Type   |
| 3. Trainer Info      | trainer_id, co_trainer| Instructor Identification & Support |
| 4. Department        | dept_name, org_unit   | Corporate Hierarchy & Alignment     |
| 5. Project           | project_name, tech    | Applied Project Execution           |
| 6. Attendance        | attendance_pct, status| Engagement & Commitment Tracking    |
| 7. Batch Metadata    | shift, start_month    | Cohort Scheduling & Logistics       |
| 8. College Metadata  | tier, degree, major   | Institutional Profiling             |
| 9. Communication     | slack_activity, score | Soft Skill & Channel Engagement     |
| 10. Learning         | lms_score, quiz_avg   | Academic Outcome & Skill Assessment |
| 11. Placement        | ppo_interest, status  | Hires, Offers, Conversion Pipeline  |
| 12. Post Internship  | return_offer_intent   | Post-Program Retention & Alumni     |
| 13. Administrative   | source_ip, form_ver   | Audit Trail & Ingestion Provenance  |
+----------------------+-----------------------+-------------------------------------+
```

### 3.1 Field Specifications by Category

#### Category 1: Intern Information
* **`cgpa` (Float):** Intern's Cumulative Grade Point Average. Range: `0.0` to `10.0`. Validated via float parser. Used to correlate academic standing with satisfaction.
* **`gender` (Categorical):** Male / Female / Non-Binary / Prefer Not to Say. Cleaned via enum lookup.
* **`year_of_study` (Integer):** Academic year (1, 2, 3, 4). Validated via range check `[1..5]`.

#### Category 2: Internship Metadata
* **`internship_domain` (Categorical):** Track name (e.g., `Data Science`, `Fullstack Web`, `Cloud Engineering`). Mapped to domain taxonomy.
* **`internship_mode` (Categorical):** `Remote`, `Hybrid`, `In-Person`. Validated against allowed values.
* **`completion_status` (Categorical):** `Active`, `Completed`, `Dropped`, `Extended`. Default: `"Completed"`.

#### Category 3: Trainer Information
* **`trainer_id` (String):** Unique instructor ID (`TRN-XXXX`).
* **`co_trainer_name` (String):** Secondary instructor or teaching assistant name.

#### Category 4: Department
* **`department_name` (String):** Organization unit (e.g., `Core AI Lab`, `Enterprise Solutions`).
* **`business_unit` (String):** Higher-level corporate division.

#### Category 5: Project
* **`project_name` (String):** Assigned capstone project title.
* **`project_tech_stack` (Text):** Comma-separated technologies used (e.g., `Python, FastAPI, SQLite`).

#### Category 6: Attendance
* **`attendance_status` (Categorical):** `Present`, `Absent`, `Late`, `Excused`.
* **`attendance_percentage` (Float):** Cumulative program attendance (`0.0` to `100.0`). Clamped and validated.

#### Category 7: Batch Metadata
* **`batch_shift` (Categorical):** `Morning`, `Afternoon`, `Evening`.
* **`batch_start_date` (Date):** ISO date format (`YYYY-MM-DD`).

#### Category 8: College Metadata
* **`college_tier` (Categorical):** `Tier 1`, `Tier 2`, `Tier 3`, `International`.
* **`degree_program` (String):** `B.Tech`, `B.Sc`, `M.Tech`, `MCA`.

#### Category 9: Communication
* **`responsiveness_rating` (Rating):** 1 to 5 scale evaluating communication speed.
* **`presentation_score` (Float):** `0.0` to `100.0` score on soft skill presentations.

#### Category 10: Learning
* **`lms_completion_pct` (Float):** LMS module progress percentage (`0.0` to `100.0`).
* **`assessment_score` (Float):** Average technical assessment percentage.

#### Category 11: Placement
* **`ppo_interest` (Boolean):** `1` (Interested in Pre-Placement Offer) or `0` (Not Interested).
* **`interview_readiness_rating` (Rating):** Self-assessed or mentor-assessed interview readiness (1-5).

#### Category 12: Post Internship
* **`post_internship_requests` (Text):** Freeform requests for recommendation letters, extended tenure, or placement support.
* **`return_offer_status` (Categorical):** `Pending`, `Accepted`, `Declined`, `N/A`.

#### Category 13: Administrative
* **`submission_source` (Categorical):** `Google Form`, `Microsoft Form`, `Custom Portal Upload`.
* **`questionnaire_version` (String):** Questionnaire version tag (e.g., `v2.1_2026`).

---

## SECTION 4: Dynamic Columns

Dynamic columns allow companies to introduce custom survey questions without modifying system code, database DDL, or application code.

### 4.1 Detection & Taxonomy Engine
Dynamic columns are detected automatically during file schema profiling using **Header Pattern Matching** and **Value Distribution Analysis**:

```
+-----------------------------------------------------------------------------------+
|                        DYNAMIC COLUMN CLASSIFICATION FLOW                         |
+--------------------+-------------------------+------------------------------------+
| Column Header      | Pattern / Type Match    | Classified Metadata Target         |
+--------------------+-------------------------+------------------------------------+
| "Rate Leadership"  | `*rating*`, Numeric 1-5 | `dynamic_rating` -> `rating_leadership` |
| "Hackathon Quality"| Numeric 1-5             | `dynamic_rating` -> `rating_hackathon`  |
| "Preferred Tools"  | String / CSV Text       | `dynamic_text`   -> `text_tools`        |
| "Is Work-Life Good"| Yes/No/Boolean          | `dynamic_bool`   -> `bool_worklife`     |
+--------------------+-------------------------+------------------------------------+
```

### 4.2 Dynamic Classification Rules
1. **Dynamic Rating:** If header contains *"Rating"*, *"Score"*, *"Rate"* AND values are numeric within `[1..5]`, it is stored as `dynamic_rating_<metric_key>`.
   * *Examples:* `Leadership Rating`, `Innovation Rating`, `Problem Solving`, `Hackathon Quality`, `Career Guidance`, `Work-Life Balance`.
2. **Dynamic Text:** Freeform text headers not matching mandatory NLP fields.
   * *Examples:* `Preferred Tools`, `Future Skills`, `Mentorship Comments`.
3. **Dynamic Boolean:** Binary questions returning boolean-like values.

### 4.3 Storage & Validation Architecture
* Dynamic numeric ratings are validated against the standard rating rule (`1 <= val <= 5`).
* Dynamic fields are stored in a flexible **EAV / JSON document structure** (`dynamic_attributes` JSON field) alongside standard flat records.
* Indexed dynamically in the analytical metadata repository for rapid filtering.

### 4.4 Dashboard & Comparison Behavior
* **Dynamic Widget Generation:** The dashboard dynamically renders UI cards, gauge charts, and trend graphs for any newly detected `dynamic_rating` fields without frontend code deployments.
* **Cross-Questionnaire Normalization:** When comparing Month 1 (without *Innovation Rating*) against Month 2 (with *Innovation Rating*), the platform uses **weighted mean scaling** and ignores missing historical dynamic columns gracefully without breaking baseline comparisons.

---

## SECTION 5: Column Naming Standards

To achieve seamless dynamic header ingestion, the platform enforces strict normalization standards.

### 5.1 Syntax & Case Rules
* **Case:** All canonical names are strictly `lower_snake_case`.
* **Whitespace:** Leading, trailing, and duplicate interior spaces are trimmed.
* **Special Characters:** All non-alphanumeric characters (except underscores `_`) are removed.
* **Max Length:** 64 characters.

```
Raw Input Header:  "  Rate Trainer's Communication (1-5)? "
Normalised Key:    "rate_trainers_communication_15"
Mapped Canonical:  "communication_rating"
```

### 5.2 Synonym Mapping Dictionary
The platform uses an extensible lookup dictionary (`COLUMN_NAME_MAP`) to translate variant form headers into canonical column names:

| Canonical Name | Recognized Synonyms & Variants |
| :--- | :--- |
| `timestamp` | `timestamp`, `submission_time`, `date_time`, `submitted_at` |
| `intern_name` | `intern_name`, `intern name`, `full_name`, `student_name`, `name` |
| `intern_id` | `intern_id`, `intern id`, `roll_no`, `student_id`, `emp_id` |
| `email` | `email`, `email address`, `email_id`, `student_email` |
| `college` | `college`, `college name`, `university`, `institution` |
| `batch` | `batch`, `cohort`, `group`, `training_batch` |
| `session_name` | `session_name`, `session`, `topic`, `module_name` |
| `trainer_name` | `trainer_name`, `trainer`, `instructor`, `faculty` |
| `session_date` | `session_date`, `date`, `training_date` |
| `trainer_rating` | `trainer_rating`, `rate the trainer`, `instructor_score` |
| `session_rating` | `session_rating`, `rate the session`, `course_rating` |
| `practical_examples_rating` | `practical_examples_rating`, `rate practical examples`, `hands_on_rating` |
| `communication_rating` | `communication_rating`, `rate communication`, `trainer_clarity` |
| `doubt_clarification_rating` | `doubt_clarification_rating`, `rate doubt clarification`, `qna_rating` |
| `overall_satisfaction_rating`| `overall_satisfaction_rating`, `overall satisfaction`, `csat` |
| `session_understandable` | `session_understandable`, `was the session understandable`, `comprehension` |
| `would_attend_again` | `would_attend_again`, `would you attend another session by the same trainer`, `nps` |
| `what_liked_most` | `what_liked_most`, `what did you like most`, `positives`, `highlights` |
| `what_could_be_improved` | `what_could_be_improved`, `what can be improved`, `complaints`, `feedback` |
| `suggestions` | `suggestions`, `any suggestions`, `recommendations` |
| `topics_to_learn_next` | `topics_to_learn_next`, `which topics would you like to learn next`, `desired_topics` |

### 5.3 Reserved System Names
The following names are reserved for platform-generated system fields and **MUST NOT** be used in uploaded raw file headers:  
`id`, `feedback_id`, `raw_feedback_id`, `dataset_id`, `processing_status`, `validation_status`, `quality_score`, `is_duplicate`, `created_at`, `updated_at`, `processed_at`, `tenant_id`.

---

## SECTION 6: Supported Data Types

Every column in an uploaded dataset must conform to one of the 11 supported data types:

```
+-------------------------------------------------------------------------------------+
|                              SUPPORTED DATA TYPES TABLE                             |
+--------------+-------------------------------+--------------------------------------+
| Data Type    | Validation & Allowed Ranges   | Normalization Output                 |
+--------------+-------------------------------+--------------------------------------+
| 1. String    | Printable UTF-8, 1-255 chars  | Trimmed whitespace                   |
| 2. Integer   | Whole numbers, signed/unsigned| Integer object                       |
| 3. Float     | IEEE 754 float                | Rounded float (2 decimal places)     |
| 4. Rating    | Integers in [1, 2, 3, 4, 5]   | Clamped Integer (1 to 5)             |
| 5. Boolean   | Binary truthy/falsy values    | Integer `1` or `0`                   |
| 6. Categorical| Lookup matched enum string    | Canonical Enum String                |
| 7. Date      | Valid date string (`<= TODAY`)| `YYYY-MM-DD` ISO String              |
| 8. Datetime  | Valid timestamp string        | `YYYY-MM-DD HH:MM:SS` ISO String     |
| 9. Text      | Unstructured freeform text    | Cleaned & lowercased analytical text |
| 10. JSON     | Valid JSON object/string      | Validated JSON object / String       |
| 11. Dynamic  | Inferred dynamically          | Parsed according to inferred primitive|
+--------------+-------------------------------+--------------------------------------+
```

### 6.1 Type Normalization Examples

* **Rating:** Input `" 4.0 "` -> Normalizes to `4`. Input `"5 out of 5"` -> Normalizes to `5`.
* **Boolean:** Input `"Yes"`, `"y"`, `"TRUE"`, `"1"` -> Normalizes to `1`. Input `"No"`, `"false"`, `"0"` -> Normalizes to `0`.
* **Date:** Input `"24/07/2026"` or `"July 24, 2026"` -> Normalizes to `"2026-07-24"`.
* **Text:** Input `"  VERY GOOD SESSION!  "` -> Cleaned for sentiment: `"very good session!"`.

---

## SECTION 7: Validation Rules & Fallback Strategies

The validation engine executes strict data quality enforcement before transferring records to the processed analytics store.

```
+------------------------------------------------------------------------------------+
|                             VALIDATION & PIPELINE MATRIX                           |
+--------------------+------------------------+--------------------------------------+
| Validation Check   | Rule Condition         | Action / Fallback                    |
+--------------------+------------------------+--------------------------------------+
| Missing Values     | Mandatory rating null  | Calculate mean of available ratings  |
| Duplicate Check    | Same Email + Session + Date | Retain latest; flag older duplicate|
| Rating Bound       | Rating < 1 or > 5      | Quarantine record or set Null        |
| Email Format       | Invalid RFC 5322 regex | Auto-quarantine to error log         |
| ID Format          | Non-alphanumeric       | Clean non-alphanumeric; convert uppercase|
+--------------------+------------------------+--------------------------------------+
```

### 7.1 Detailed Validation Specifications

1. **Missing Value Handling:**
   * Mandatory Text fields (`what_liked_most`, `suggestions`): Replaced with empty string `""`.
   * Mandatory Ratings (`trainer_rating`, `session_rating`): If 1 of 5 ratings is missing, impute from `overall_satisfaction_rating`. If `overall_satisfaction_rating` is missing, compute average of available numeric ratings.
2. **Duplicate Detection:**
   * Hard Duplicates: Identical `email` + `session_name` + `session_date`. The system retains the record with the latest `timestamp` and marks prior entries as `is_duplicate = 1`.
3. **Date Validation:**
   * Dates must parse to valid calendar dates. Dates in the future or prior to `2020-01-01` are flagged as invalid.
4. **Rating & Categorical Validation:**
   * Values outside `1..5` fail validation and place the record into the `validation_failed` quarantine queue for manual review.
5. **Text & Safety Validation:**
   * Freeform text undergoes HTML tag stripping, script injection filtering, and profanity masking.

---

## SECTION 8: Column Relationships & Hierarchy

Data fields exhibit strict logical dependencies and relational hierarchies across the analytics platform:

```
                      +-----------------------------+
                      |       Tenant / Company      |
                      +--------------+--------------+
                                     |
                                     v
                      +-----------------------------+
                      |      Dataset Collection     |
                      +--------------+--------------+
                                     |
                                     v
                      +-----------------------------+
                      |    Questionnaire Version    |
                      +--------------+--------------+
                                     |
                                     v
                      +-----------------------------+
                      |   Batch / Department / Org  |
                      +--------------+--------------+
                                     |
                                     v
                      +-----------------------------+
                      |     Trainer & Session       |
                      +--------------+--------------+
                                     |
                                     v
                      +-----------------------------+
                      | Intern (intern_id, email)   |
                      +--------------+--------------+
                                     |
                                     v
                      +-----------------------------+
                      | Feedback Submission Record  |
                      +-----------------------------+
```

### 8.1 Functional Dependencies
* `email` + `session_date` + `session_name` -> Unique `feedback_record`.
* `trainer_name` -> `trainer_rating`, `communication_rating`, `doubt_clarification_rating`.
* `batch` -> `department_name`, `college`, `program_domain`.
* `questionnaire_version` -> Set of expected dynamic & standard columns.

---

## SECTION 9: Platform Capability Mapping

The platform features depend on specific mandatory, optional, and dynamic columns. The table below specifies feature requirements and graceful degradation fallback strategies:

```
+-----------------------------------------------------------------------------------------------------+
|                                    PLATFORM CAPABILITY MAPPING                                      |
+-----------------------+---------------------+---------------------+---------------------------------+
| Feature               | Required Columns    | Optional / Dynamic  | Fallback Strategy               |
+-----------------------+---------------------+---------------------+---------------------------------+
| Executive Dashboard   | overall_satisfaction| department, cgpa    | Aggregate overall dataset mean  |
| Trainer Dashboard     | trainer_name, ratings| co_trainer_name    | Group under "Unassigned Trainer"|
| Sentiment & NLP Engine| text fields         | dynamic_text        | Process available text fields   |
| Topic Demand Radar    | topics_to_learn_next| requested_skills    | Fallback to keyword frequency   |
| Placement Analytics   | intern_id, college  | ppo_interest, cgpa  | Suppress placement widgets      |
| Custom Dynamic Radar  | N/A                 | dynamic_rating_*    | Suppress dynamic charts         |
+-----------------------+---------------------+---------------------+---------------------------------+
```

---

## SECTION 10: Enterprise Data Quality Scoring (DQS)

To ensure enterprise-grade analytics reliability, every uploaded dataset receives an automated **Data Quality Score (DQS)** prior to dashboard publishing.

### 10.1 Quality Dimension Metrics

1. **Completeness ($C$):** Percentage of non-null cells across mandatory and optional fields.
2. **Validity ($V$):** Percentage of records passing data type, range (1-5 ratings), and email regex constraints.
3. **Uniqueness ($U$):** Percentage of non-duplicate records ($1 - \frac{\text{Duplicates}}{\text{Total}}$).
4. **Consistency ($K$):** Rate of internal logic consistency (e.g., high rating matching positive sentiment text).
5. **Accuracy ($A$):** Ratio of values falling within expected standard deviation bounds (no outlier noise).
6. **Timeliness ($T$):** Average lag between `session_date` and upload `timestamp`.

### 10.2 Mathematical DQS Formula

$$\text{DQS} = (0.25 \times C) + (0.25 \times V) + (0.20 \times U) + (0.15 \times K) + (0.10 \times A) + (0.05 \times T)$$

Where all sub-scores are normalized between $0.0$ and $100.0$.

### 10.3 Quality Threshold Actions
* **DQS >= 85.0 (Green / Passed):** Fully ingested; promoted to production dashboards and AI models immediately.
* **70.0 <= DQS < 85.0 (Yellow / Warning):** Ingested with warning logs; flags missing/imputed fields on executive dashboards.
* **DQS < 70.0 (Red / Rejected):** Dataset auto-quarantined. Processing halts, and a Quality Rejection Report is generated for the uploader.

---

## SECTION 11: Example Dataset Layout Templates

*(Note: In accordance with specification standards, these templates define field headers and metadata contracts only. No sample data records are generated.)*

### 11.1 Minimal Dataset Specification Header Layout
`timestamp,intern_name,intern_id,email,college,batch,session_name,trainer_name,session_date,trainer_rating,session_rating,practical_examples_rating,communication_rating,doubt_clarification_rating,overall_satisfaction_rating,session_understandable,would_attend_again,what_liked_most,what_could_be_improved,suggestions,topics_to_learn_next`

### 11.2 Standard Dataset Specification Layout Matrix

| Field Name | Type | Mandatory? | Canonical Mapping |
| :--- | :--- | :--- | :--- |
| `timestamp` | Datetime | Yes | `timestamp` |
| `intern_name` | String | Yes | `intern_name` |
| `intern_id` | String | Yes | `intern_id` |
| `email` | String | Yes | `email` |
| `college` | String | Yes | `college` |
| `batch` | String | Yes | `batch` |
| `session_name` | String | Yes | `session_name` |
| `trainer_name` | String | Yes | `trainer_name` |
| `session_date` | Date | Yes | `session_date` |
| `trainer_rating` | Rating | Yes | `trainer_rating` |
| `session_rating` | Rating | Yes | `session_rating` |
| `practical_examples_rating` | Rating | Yes | `practical_examples_rating` |
| `communication_rating` | Rating | Yes | `communication_rating` |
| `doubt_clarification_rating` | Rating | Yes | `doubt_clarification_rating` |
| `overall_satisfaction_rating`| Rating | Yes | `overall_satisfaction_rating` |
| `session_understandable` | Boolean | Yes | `session_understandable` |
| `would_attend_again` | Boolean | Yes | `would_attend_again` |
| `what_liked_most` | Text | Yes | `what_liked_most` |
| `what_could_be_improved` | Text | Yes | `what_could_be_improved` |
| `suggestions` | Text | Yes | `suggestions` |
| `topics_to_learn_next` | Text | Yes | `topics_to_learn_next` |

### 11.3 Enterprise Dataset Specification Layout Matrix (Extended)

| Field Name | Type | Mandatory? | Category / Role |
| :--- | :--- | :--- | :--- |
| *All 21 Standard Fields* | Various | Yes | Core Ingestion Schema |
| `cgpa` | Float | No | Intern Information |
| `internship_domain` | Categorical | No | Internship Metadata |
| `department_name` | String | No | Department |
| `attendance_percentage` | Float | No | Attendance |
| `ppo_interest` | Boolean | No | Placement |
| `dynamic_rating_leadership` | Rating | Dynamic | Custom Questionnaire Metric |
| `dynamic_rating_innovation` | Rating | Dynamic | Custom Questionnaire Metric |
| `dynamic_text_preferred_tools` | Text | Dynamic | Custom Questionnaire Metric |

---

## SECTION 12: Dataset Evolution Strategy

As internship questionnaires evolve from **Month 1** to **Month 2**, **Mid-Term**, and **Final Evaluations**, the platform maintains cross-version compatibility without requiring database schema changes or code rewrites.

```
Month 1 Survey (Basic 5 Ratings) ───┐
Month 2 Survey (+ Innovation Rating)├───> Schema Normalization Layer ───> Unified Analytics Model
Final Survey (+ Placement & PPO) ───┘   (Canonical + Dynamic JSON)
```

### 12.1 Schema Versioning & Forward Compatibility
1. **Canonical Decoupling:** The ingestion engine maps incoming variant headers to canonical standard names. Unmatched headers are auto-promoted to `dynamic_attributes` JSON storage.
2. **Version Pinning:** Each uploaded file is assigned a `questionnaire_version_id`. Historical datasets retain their original schema definition while remaining queryable through unified views.
3. **Additive Metric Comparisons:** When running longitudinal reports across Month 1 and Final surveys, shared canonical metrics (e.g., `trainer_rating`) are compared directly, while newly added dynamic metrics are displayed with "N/A - Introduced in Month 2" annotations.

---

## SECTION 13: Implementation & Architecture Recommendations

### 13.1 Ingestion & ETL Pipeline
* **Batch Profiling:** Perform fast streaming header validation before committing data to storage.
* **Asynchronous Cleaning:** Process NLP text cleaning, sentiment extraction, and complaint taxonomy categorization via background worker tasks.

### 13.2 Storage & Database Layer
* **Hybrid Storage:** Store canonical mandatory and optional fields in indexed database columns; store dynamic extensions in a JSONB document field for query flexibility.
* **Partitioning Strategy:** Partition data by `tenant_id` and `batch` to maintain scalable query performance across millions of feedback records.

### 13.3 AI & NLP Integration
* **Hybrid Classification:** Combine fast keyword-based taxonomies (TextBlob/VADER) for complaint detection with LLM zero-shot classifiers for dynamic text fields.
* **Vector Indexing:** Index qualitative text fields (`what_liked_most`, `what_could_be_improved`) into vector storage to enable semantic search across feedback cohorts.

### 13.4 Scalability & Performance Guidelines
* Enforce strict input chunking (e.g., 5,000 rows per ETL chunk).
* Cache aggregated KPI metrics at the batch and trainer levels to ensure sub-second dashboard rendering times.

---

**END OF DATASET SPECIFICATION DOCUMENT (DSD v2.0)**  
*Voice of Interns™ Enterprise Data Governance Board*

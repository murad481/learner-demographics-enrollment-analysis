# EduPro — Learner Demographics and Course Enrollment Behavior Analysis

An end-to-end data analytics project based on the supplied EduPro online-learning workbook. The repository includes staged Jupyter notebooks, a de-identified dataset copy, a black/charcoal Streamlit dashboard, a research paper, and an executive summary.

## Project deliverables

1. **Research paper:** `reports/09_edupro_research_paper.docx` and `.pdf` — EDA, methodology, findings, KPI definitions, limitations, and recommendations.
2. **Streamlit dashboard:** `dashboard/app.py` and `dashboard/data_utils.py` — local interactive analytics with a black/charcoal theme and filters for age group, recorded gender, course category, and course level.
3. **Executive summary:** `reports/10_edupro_executive_summary_government_stakeholders.docx` and `.pdf` — concise findings, caveats, and recommended actions for public-sector education stakeholders and digital-learning programme planners.

## Project structure

```text
learner-demographics-enrollment-analysis/
├── .streamlit/
│   └── config.toml
├── dashboard/
│   ├── app.py
│   └── data_utils.py
├── dataset/
│   ├── EduPro_Online_Platform.xlsx
│   └── README.md
├── notebooks/
│   ├── 01_edupro_data_overview_eda.ipynb
│   ├── 02_edupro_learner_demographics.ipynb
│   ├── 03_edupro_business_applications.ipynb
│   ├── 04_edupro_problem_statement_analysis.ipynb
│   ├── 05_edupro_dataset_fields_and_schema.ipynb
│   ├── 06_edupro_key_analytical_questions.ipynb
│   ├── 07_edupro_analytical_methodology.ipynb
│   └── 08_edupro_key_performance_indicators.ipynb
├── reports/
│   ├── 09_edupro_research_paper.docx
│   ├── 09_edupro_research_paper.pdf
│   ├── 10_edupro_executive_summary_government_stakeholders.docx
│   ├── 10_edupro_executive_summary_government_stakeholders.pdf
│   └── edupro_kpi_snapshot.json
├── visualizations/
├── requirements.txt
└── README.md
```

## Run the dashboard on Windows

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run dashboard/app.py
```

## Run the dashboard on macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run dashboard/app.py
```

The application loads `dataset/EduPro_Online_Platform.xlsx` by default. A replacement Excel workbook can be uploaded in the dashboard sidebar if it contains the four required sheets and the required analytical fields. The app source is provided for local execution; the project is not hosted as a public web service.

## Dataset profile and validation

The original source workbook contains 3,000 Users, 60 Teachers, 60 Courses, and 10,000 Transactions (27 columns across the four sheets). The analysis joins transaction records to each dimension table using UserID, CourseID, and TeacherID. The original workbook passed checks for missing cells, duplicate primary keys, unmatched foreign keys, and transaction row-count preservation.

The packaged dashboard workbook is a de-identified copy. It removes `UserName`, `Email`, and `TeacherName` while preserving the fields needed for the analysis and dashboard. The original source workbook is not modified.

## Interpretation guardrails

- Transaction counts describe recorded enrollments, not logins, lesson activity, learning time, completion, retention, or learning outcomes.
- The workbook includes learner ages 15–35 and only the Female/Male gender values recorded in the source; it is not a complete measure of inclusion or access.
- The transaction `Amount` field is reported in workbook units because the source does not specify a currency or settlement rules. Do not describe it as audited revenue or profit.
- The dataset is a single-platform workbook, not a representative sample of a national or wider learner population.
- Repeated transactions from the same learners limit ordinary row-level statistical tests; inferential outputs should be treated as exploratory.
- Before public release, confirm that the sanitized dataset is the one being shared and review any local copies or exports for personal information.

## Suggested Git workflow

```bash
git init
git add README.md requirements.txt .streamlit dashboard dataset notebooks reports visualizations
git commit -m "Add EduPro learner demographics and enrollment analysis"
```

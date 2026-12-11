# EduPro Project - Submission Checklist

Project: **Learner Demographics and Course Enrollment Behavior Analysis on EduPro**

## Required deliverables

- [x] **Research paper** - `reports/09_edupro_research_paper.docx` and `reports/09_edupro_research_paper.pdf`
- [x] **Streamlit dashboard source** - `dashboard/app.py`, `dashboard/data_utils.py`, and `.streamlit/config.toml`
- [x] **Executive summary for government stakeholders** - `reports/10_edupro_executive_summary_government_stakeholders.docx` and `.pdf`

## Supporting project files

- [x] De-identified Excel workbook in `dataset/EduPro_Online_Platform.xlsx`
- [x] Eight numbered Jupyter notebooks in `notebooks/`
- [x] Supporting charts in `visualizations/`
- [x] Installation and run instructions in `README.md`
- [x] Dependencies listed in `requirements.txt`

## Verification notes

- The original source workbook contains 3,000 learners, 60 teachers, 60 courses, and 10,000 transaction/enrollment records.
- All primary keys are unique; the three transaction foreign-key relationships have zero unmatched references; joins preserve all 10,000 transaction rows.
- The packaged workbook removes learner names, learner email addresses, and teacher names. It retains the analytical fields and IDs required by the notebooks and dashboard.
- All eight notebooks were executed against the packaged, de-identified workbook after standardizing age groups to **Under 18, 18-25, 26-35, 36-45, and 46+**. No notebook execution errors or email addresses were found in saved notebook outputs.
- The dashboard Python files pass syntax compilation and the data-loading/filtering layer was smoke-tested. The Streamlit UI is supplied for local execution; it is not hosted as a public service and was not launched in this build environment.

## Run the dashboard

From the project root, create and activate a virtual environment, install the requirements, and run:

```bash
pip install -r requirements.txt
streamlit run dashboard/app.py
```

## Interpretation limits

Enrollment records are not a substitute for login activity, time-on-task, attendance, course completion, retention, or learning outcomes. The dataset is one platform's workbook, not a representative national sample. The `Amount` field is reported in workbook units because a currency is not specified in the source.

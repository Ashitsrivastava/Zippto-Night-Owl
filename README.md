# Zippto Night Owl — Quick Commerce Business Analytics

## Project Overview

Zippto Night Owl is an end-to-end data analytics case study investigating whether late-night grocery delivery (12 AM–4 AM IST) is financially sustainable.

The project analyzes approximately 340K raw order records to evaluate data quality, customer behaviour, delivery performance, unit economics, and a randomized free-delivery experiment.

## Live Dashboard

**Streamlit Dashboard:** https://zippto-night-owl-6ujkt8vjcfyxhozvwpslzo.streamlit.app/

**GitHub Repository:** https://github.com/Ashitsrivastava/Zippto-Night-Owl

## Business Questions

- How many delivered orders remain after data cleaning?
- Which cities generate the highest net GMV?
- What proportion of orders occur during Night hours?
- How do Day and Night AOV and delivery performance compare?
- Are Night operations contribution-positive?
- Which cities have the weakest Night profitability?
- How frequently do Night customers repeat?
- How does the free-delivery experiment affect order frequency and contribution?

## Tech Stack

- Python, Pandas, NumPy, SciPy
- SQL and SQLite
- Streamlit
- Plotly
- Git and GitHub

## Key Data Quality Findings

- Raw order records: 340,249
- Duplicate order rows removed: 3,702
- QA/test orders excluded: 900 unique orders
- UTC-stamped raw rows identified: 102,224
- City names standardized across four cities
- Refund rows matched to their original delivered orders
- Business analysis uses normalized IST timestamps

## Key Business Results

| Metric | Result |
|---|---:|
| Delivered orders | 316,981 |
| Night order share since launch | 16.89% |
| Day AOV | ₹575.30 |
| Night AOV | ₹475.08 |
| Day contribution/order | +₹94.88 |
| Night contribution/order | -₹25.62 |
| Night repeat customer rate | 85.72% |
| Day refund rate | 1.81% |
| Night refund rate | 2.72% |

## Night Profitability

Night operations generated a total contribution loss of ₹6,68,313.43 after accounting for ₹20,97,600 in Night store costs.

| City | Night Contribution / Order |
|---|---:|
| Bengaluru | -₹5.61 |
| Mumbai | -₹13.36 |
| Gurugram | -₹55.24 |
| Hyderabad | -₹56.49 |

## A/B Experiment

The experiment compared free delivery against the control group using customer-level assignment.

| Metric | Control | Free Delivery |
|---|---:|---:|
| Assigned customers | 20,902 | 21,098 |
| Night orders/user | 0.6375 | 0.7317 |
| Night contribution/user | -₹7.87 | -₹27.15 |

- Night order frequency lift: +14.79%.
- Order-frequency difference was statistically significant (p less than 0.001).
- Estimated Night contribution per assigned user was ₹19.28 lower in the free-delivery group.

**Conclusion:** More orders do not automatically mean more profit. Universal free delivery should not be rolled out without improving Night unit economics.

## Project Deliverables

- `reports/Zippto_Night_Owl_Final_Report.md` — Complete analysis and findings.
- `reports/Zippto_CFO_Decision_Memo.md` — Executive decision memo.
- `sql/05_final_submission_answers.sql` — SQL answers to the 12 business questions.
- `dashboard/app_public.py` — Public dashboard application.
- `dashboard/public_data.db` — Dashboard-safe database.

## Run Dashboard Locally

Install dependencies:

```bash
pip install streamlit pandas plotly
```

Run:

```bash
streamlit run dashboard/app_public.py
```

## Limitations

- Night store costs depend on the fixed-cost allocation assumptions used in the analysis.
- Experiment contribution estimates use proportional allocation of Night store costs.
- Weekly treatment-effect analysis shows that Night-order frequency lift declined from +40.08% in Week 1 to -0.03% in Week 8. This suggests a weakening effect but does not prove novelty was the cause.
- The original raw datasets and full local database are not included in the public repository.

## Business Recommendation

Avoid universal free-delivery expansion. Prioritize Night operational efficiency, improve basket economics, investigate weaker-performing cities, and evaluate contribution per assigned customer before scaling.

---

**Author:** Ashit Srivastava  
**Project:** Zippto Night Owl — Data Analytics Case Study
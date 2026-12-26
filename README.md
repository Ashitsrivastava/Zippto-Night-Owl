\# Zippto Night Owl – Quick Commerce Business Analytics



\## Project Overview



Zippto Night Owl is an end-to-end Data Analytics case study focused on understanding the business performance, operational efficiency, customer behaviour, and profitability of a quick-commerce platform.



The project analyzes order-level data to identify business opportunities, evaluate late-night operations, measure delivery performance, and assess the impact of a free-delivery experiment.



\## Business Objectives



\- Analyze overall order and revenue performance.

\- Identify high-performing cities and peak ordering hours.

\- Evaluate delivery performance and on-time delivery rates.

\- Compare Day vs Night business performance.

\- Measure Night Owl store profitability.

\- Evaluate the impact of a free-delivery A/B experiment.

\- Build an interactive business intelligence dashboard.



\## Tech Stack



\- Python

\- Pandas and NumPy

\- SQL

\- SQLite

\- Streamlit

\- Plotly

\- VS Code



\## Project Structure



```text

Zippto-Night-Owl/

│

├── dashboard/

│   └── app.py

│

├── data/

│   ├── raw/

│   ├── processed/

│   └── zippto.db

│

├── notebooks/

├── outputs/

├── reports/

├── sql/

│

├── ab\_test\_analysis.py

├── eda\_analysis.py

├── load\_database.py

├── night\_contribution\_analysis.py

├── prepare\_analysis\_data.py

├── README.md

└── .gitignore

```



\## Data Cleaning \& Preparation



\- Audited duplicate order IDs.

\- Removed duplicate records after validating business fields.

\- Standardized inconsistent city names.

\- Normalized timestamps using source-specific timezone assumptions.

\- Excluded 900 QA/test orders from business analysis.

\- Validated customer, store, rider, and experiment relationships.

\- Prepared analysis-ready datasets.



\## Key Business Findings



\### 1. Order Performance



\- Total analyzed orders: 335,647

\- Delivered orders: 316,981

\- Delivery success rate: 94.44%



\### 2. Delivery Performance



\- Average delivery time: 9.44 minutes

\- Overall on-time delivery rate: 67.82%

\- Late deliveries: 32.18%



\### 3. Night vs Day Profitability



Night operations are defined as 12 AM–4 AM IST.



| Metric | Day | Night |

|---|---:|---:|

| Delivered Orders | 144,383 | 29,343 |

| Contribution | ₹14,030,313.76 | -₹668,313.43 |

| Contribution / Order | ₹97.17 | -₹22.78 |



Night operations show negative contribution after allocating fixed Night Owl store costs.



\### 4. A/B Testing



The free-delivery experiment was evaluated using assigned customers, including customers with zero Night orders.



\- Control customers: 20,902

\- Free-delivery customers: 21,098

\- Control Night orders per assigned user: 0.6375

\- Free-delivery Night orders per assigned user: 0.7317

\- Observed lift: +14.79%



The result indicates higher Night order frequency in the free-delivery group. However, increased order frequency alone does not establish improved profitability.



\## Interactive Dashboard



The project includes a Streamlit dashboard for exploring:



\- Business KPIs

\- City performance

\- Hourly order trends

\- Order status distribution

\- Night vs Day comparisons

\- A/B experiment results



\### Run Locally



```bash

pip install -r requirements.txt

streamlit run dashboard/app.py

```



\## Business Recommendation



Night operations should not be expanded indiscriminately based only on order growth.



Management should investigate city-level Night profitability, optimize fixed store costs, and evaluate the incremental economics of free delivery before considering wider rollout.



\## Project Status



Data cleaning, exploratory analysis, SQL analysis, A/B testing, database creation, and initial Streamlit dashboard implementation completed.



Further validation, documentation, and deployment are planned.



\---



\*\*Author:\*\* Ashit Srivastava  

\*\*Project:\*\* Zippto Night Owl – Data Analytics Case Study


\# ZIPPTO NIGHT OWL

\## Late-Night Delivery: Business Performance, Unit Economics \& Experiment Analysis



\*\*Project:\*\* Zippto Night Owl

\*\*Analysis period:\*\* 3 August 2026 – 23 November 2026

\*\*Night delivery launch:\*\* 28 September 2026

\*\*Database:\*\* SQLite

\*\*Analysis tools:\*\* Python, Pandas, NumPy, SciPy, SQL, Streamlit

\*\*Repository:\*\* https://github.com/Ashitsrivastava/Zippto-Night-Owl

\*\*Live dashboard:\*\* https://zippto-night-owl-6ujkt8vjcfyxhozvwpslzo.streamlit.app/



\---



\# 1. Executive Summary



Zippto introduced midnight-to-4 AM grocery delivery in four cities and tested free delivery for randomly assigned customers.



The analysis evaluates whether late-night delivery generates sustainable contribution and whether free delivery improves customer ordering behaviour.



The central finding is that \*\*Night delivery generates more orders under the free-delivery experiment, but the Night business is contribution-negative after fixed store costs.\*\*



Key findings:



\- 316,981 delivered orders remained after data cleaning.

\- Night orders represented 16.89% of delivered orders since launch.

\- Night contribution was -₹25.62 per delivered order.

\- Day contribution was +₹94.88 per delivered order.

\- Night repeat customer rate was 85.72%.

\- Free delivery increased Night orders per assigned customer by 14.79%.

\- The experiment's Night contribution per assigned customer was lower in the free-delivery group.



\*\*Recommendation:\*\* Do not roll out free Night delivery universally. First improve Night unit economics, review city-level performance, and test targeted operational changes.



\# 2. Business Problem and Analytical Scope



The business question is:



\*\*Are late-night grocery orders making or losing money?\*\*



The project evaluates:



1\. Data quality and reliability.

2\. Night versus Day customer and operational performance.

3\. Contribution margin after variable and fixed costs.

4\. City-level Night profitability.

5\. Customer repeat behaviour.

6\. Refund behaviour.

7\. Free-delivery experiment results.

8\. Business recommendations for the next operating period.



\## Definitions



\- Night: Orders placed from 00:00 to before 04:00 IST.

\- Day: All other hours.

\- Launch date: 28 September 2026.

\- Delivered orders: Orders with status `DELIVERED`.

\- Repeat Night customer: A customer with at least two delivered Night orders.

\- Experiment analysis: Intention-to-treat (ITT), including every assigned customer, including those with zero eligible Night orders.



\# 3. Data Quality and Cleaning (M1)



The original order dataset contained 340,249 rows.



The raw audit identified duplicate order IDs, inconsistent city names, mixed timestamp conventions, test orders and separate refund records.



\## 3.1 Data quality audit



| Data quality issue | Finding | Treatment |

|---|---:|---|

| Raw order rows | 340,249 | Audited before cleaning |

| Unique order IDs | 336,547 | Retained unique orders |

| Duplicate rows removed | 3,702 | Deduplicated by order ID |

| Duplicate complete rows | 1,133 | Included in duplicate audit |

| Test/QA orders | 900 unique orders | Excluded from business analysis |

| Raw UTC timestamp rows | 102,224 | Converted to IST |

| Raw timestamps without timezone suffix | 238,025 | Interpreted as IST |

| Unmatched customers after cleaning | 0 | Validated customer relationships |

| Invalid timestamps after cleaning | 0 | Validated normalized timestamps |



The raw dataset contained 917 test rows because some test records were duplicated. After deduplication, 900 unique test orders were excluded.



\## 3.2 City normalization



Multiple spellings referred to the same four cities.



| Original city values | Standardized city |

|---|---|

| Bombay, mumbai | Mumbai |

| bengaluru, Bangalore, BLR | Bengaluru |

| Gurgaon, gurugram | Gurugram |

| hyderabad, Hyd | Hyderabad |



All city records were standardized to Bengaluru, Mumbai, Gurugram and Hyderabad.



\## 3.3 Timestamp normalization



The source systems used different timestamp conventions:



\- App: 238,025 timestamps without explicit timezone suffix, interpreted as IST.

\- Legacy POS: 102,224 timestamps explicitly stored in UTC.



Legacy POS timestamps were converted to IST for consistent business reporting.



The normalized dataset contains IST-based order dates and hours, allowing consistent Night and Day classification.



\## 3.4 Refund handling



Refunds were stored as separate negative-value records with an `-R` suffix in the order ID.



Refunds were linked to their original delivered orders. Refund amounts were attributed to the original order's city and order time band rather than the refund record's timestamp.



All 10,005 refund records matched original delivered orders. No unmatched refunds remained.



\## 3.5 Final cleaned dataset



| Metric | Result |

|---|---:|

| Unique analyzed orders | 335,647 |

| Delivered | 316,981 |

| Refunded | 10,005 |

| Cancelled | 8,661 |

| Test orders excluded | 900 |

| Duplicate rows removed | 3,702 |



The cleaned dataset was validated before business KPI and profitability calculations.



\# 4. Business Questions and Answers (M3)



\## Q1. How many delivered orders remained after cleaning?



\*\*Answer: 316,981 delivered orders.\*\*



\## Q2. What was net GMV by city since launch?



Net GMV includes delivered GMV adjusted for linked negative refund records.



| Rank | City | Net GMV |

|---:|---|---:|

| 1 | Bengaluru | ₹32,123,771.74 |

| 2 | Mumbai | ₹29,164,027.49 |

| 3 | Gurugram | ₹17,017,372.66 |

| 4 | Hyderabad | ₹16,815,852.52 |



Bengaluru generated the highest net GMV.



\## Q3. What percentage of delivered orders were Night orders?



| Metric | Value |

|---|---:|

| Total delivered orders since launch | 173,726 |

| Delivered Night orders | 29,343 |

| Night share | 16.89% |



Night delivery represents a meaningful share of post-launch delivered order volume.



\## Q4. What was the average order value for Night versus Day?



| Hour band | Delivered orders | Average GMV |

|---|---:|---:|

| Day | 144,383 | ₹575.30 |

| Night | 29,343 | ₹475.08 |



Night orders had a lower average order value than Day orders.



\## Q5. What was the on-time delivery percentage?



On-time means actual delivery time was less than or equal to promised delivery time.



| Hour band | On-time orders | On-time rate |

|---|---:|---:|

| Day | 96,136 | 66.58% |

| Night | 23,566 | 80.31% |



Night delivery had a higher on-time percentage than Day delivery.



\## Q6. What was contribution margin per order for Night versus Day?



\### Contribution methodology



Net revenue:



`0.22 × (GMV − Discount) + Delivery Fee`



Contribution:



`Net Revenue − Rider Cost − Packaging Cost − Allocated Night Store Cost`



Cost assumptions:



\- Gross margin on goods: 22%.

\- Packaging cost: ₹7 per delivered order.

\- Night rider cost: ₹58 per order for hours 00:00–03:59.

\- Night store cost: ₹2,300 per night-enabled store per night.

\- Night-enabled stores: 16.

\- Calendar nights since launch: 57.

\- Total Night store cost: ₹20,97,600.



Fixed Night store costs include all night-enabled store-nights, even when a store receives zero orders.



\### Results



| Metric | Day | Night |

|---|---:|---:|

| Delivered orders | 144,383 | 29,343 |

| Net revenue | ₹20,067,264.76 | ₹3,336,581.57 |

| Rider cost | ₹5,026,270.00 | ₹1,701,894.00 |

| Packaging cost | ₹1,010,681.00 | ₹205,401.00 |

| Night store cost | ₹0 | ₹2,097,600.00 |

| Total contribution | ₹13,699,481.55 | -₹751,693.05 |

| Contribution per order | +₹94.88 | -₹25.62 |



\*\*Finding:\*\* Day orders are contribution-positive. Night orders are contribution-negative after fixed store costs.



\## Q7. Which city has the most negative Night contribution per order?



| City | Night orders | Total Night contribution | Contribution per order |

|---|---:|---:|---:|

| Hyderabad | 5,061 | -₹285,900.42 | -₹56.49 |

| Gurugram | 5,239 | -₹285,900.42 | -₹55.24 |

| Mumbai | 8,973 | -₹119,917.87 | -₹13.36 |

| Bengaluru | 10,070 | -₹56,452.86 | -₹5.61 |



\*\*Hyderabad has the most negative contribution per Night order at -₹56.49\*\*



Gurugram has a slightly larger total Night loss, but Hyderabad performs worse on a per-order basis.



\## Q8. What percentage of Night customers were repeat customers?



| Metric | Result |

|---|---:|

| Customers with at least one delivered Night order | 8,968 |

| Customers with at least two delivered Night orders | 7,687 |

| Night repeat rate | 85.72% |



Night customers show strong repeat behaviour.



\## Q9. What was the refund rate for Night versus Day?



Refund rate:



`Refunded GMV ÷ Delivered GMV × 100`



Refunds are attributed to their original delivered orders.



| Hour band | Delivered GMV | Refunded GMV | Refund rate |

|---|---:|---:|---:|

| Day | ₹83,063,651.18 | ₹1,503,782.75 | 1.81% |

| Night | ₹13,940,154.26 | ₹378,998.28 | 2.72% |



Night refund rate was higher than Day refund rate.



\## Q10. How many duplicate rows were removed?



\*\*3,702 duplicate order rows\*\* were removed during raw data cleaning.



\## Q11. How many raw rows had UTC timestamps?



\*\*102,224 raw rows\*\* had explicit UTC timestamps, all from the legacy POS source.



\## Q12. How did free delivery affect Night orders per assigned user?



The experiment included 42,000 assigned customers.



| Group | Assigned users | Night orders | Night orders per user |

|---|---:|---:|---:|

| Control | 20,902 | 13,324 | 0.6375 |

| Free delivery | 21,098 | 15,438 | 0.7317 |



Percentage lift:



`((0.7317 − 0.6375) ÷ 0.6375) × 100`



\*\*Night order lift: +14.79%.\*\*



\# 5. Unit Economics and Profitability (M2)



The profitability analysis shows that order volume alone is not a reliable measure of business success.



Day delivery generates positive contribution of ₹94.88 per order.



Night delivery generates negative contribution of ₹25.62 per order after including fixed store costs.



The Night business therefore needs improvement in one or more of these areas:



1\. Increase average order value.

2\. Improve delivery fee or pricing economics.

3\. Reduce rider operating cost.

4\. Improve order density per enabled store-night.

5\. Reassess Night store coverage in weaker cities.

6\. Reduce refunds and operational failures.



City-level analysis suggests that Hyderabad and Gurugram need priority attention.



\# 6. A/B Experiment Analysis (M4)



\## 6.1 Experiment design



The experiment compared free delivery with a control group.



| Group | Assigned customers |

|---|---:|

| Control | 20,902 |

| Free delivery | 21,098 |

| Total | 42,000 |



Customers were assigned at the customer level.



The analysis uses an intention-to-treat approach. All assigned users are included, including customers with zero eligible Night orders.



Orders before the assignment timestamp are excluded.



\## 6.2 Primary experiment outcome



| Metric | Control | Free delivery |

|---|---:|---:|

| Night orders per assigned user | 0.6375 | 0.7317 |



\- Absolute difference: approximately +0.0943 Night orders per user.

\- Relative lift: +14.79%.

\- 95% confidence interval for the difference: approximately +0.0652 to +0.1234.

\- Welch test p-value: less than 0.001.



The Night order frequency improvement is statistically significant.



\## 6.3 Additional experiment outcomes



| Metric per assigned customer | Control | Free delivery | Difference |

|---|---:|---:|---:|

| Total orders | 4.3089 | 4.4395 | +0.1306 |

| Delivered orders | 4.0588 | 4.1857 | +0.1269 |

| Delivered GMV | ₹2,266.56 | ₹2,339.15 | +₹72.60 |

| Refunded orders | 0.1340 | 0.1363 | +0.0023 |

| Cancelled orders | 0.1162 | 0.1175 | +0.0013 |

| Delivered discount | ₹47.03 | ₹48.46 | +₹1.43 |

| Delivery fee | ₹67.26 | ₹51.81 | -₹15.45 |



The delivered GMV difference was statistically significant in the unadjusted test.



The refund and cancellation differences were not statistically significant.



A seven-outcome Bonferroni threshold of 0.00714 was used for multiple-comparison interpretation. The delivered discount difference did not meet that threshold.



\## 6.4 Contribution impact



An all-period contribution analysis estimated:



| Metric per assigned customer | Control | Free delivery |

|---|---:|---:|

| Contribution | ₹315.78 | ₹301.47 |



Difference: \*\*-₹14.31 per assigned customer.\*\*



The estimated difference was statistically significant, with a 95% confidence interval of approximately -₹20.39 to -₹8.23.



A separate Night-only operational contribution analysis estimated:



| Metric per assigned customer | Control | Free delivery |

|---|---:|---:|

| Night contribution | -₹7.87 | -₹27.15 |



Difference: \*\*-₹19.28 per assigned customer.\*\*



95% confidence interval: approximately -₹20.44 to -₹18.13.



This Night-only contribution estimate allocates fixed Night store costs proportionally to delivered Night orders across the full Night operating population. It is an operational allocation, not a fully independent randomized fixed-cost estimate. The 581 Night orders before assignment are included in the overall store-cost denominator but excluded from the post-assignment experiment comparison.



\## 6.5 Experiment conclusion



Free delivery increased Night order frequency by 14.79%, but the contribution results indicate weaker economics for the free-delivery group.



More orders do not automatically mean more profit.



\*\*Recommendation:\*\* Do not launch free Night delivery universally. Run a more targeted test after improving Night unit economics.



\## 6.6 Experiment limitations and further validation



\- Customer-level random assignment supports an ITT comparison.

\- Pre-experiment total order frequency was similar between groups: 3.6161 versus 3.6180 orders per customer; p = 0.9516.

\- Pre-experiment active rates were 86.37% and 87.39%, respectively. These should be reported rather than assuming perfect baseline balance.

\- The experiment began at 05:30 IST on launch day. Night orders before assignment on that date must not be included in post-assignment experiment outcomes.

\- ### Weekly Treatment Effect and Novelty Decay Analysis

The Night-order frequency impact of Free Delivery was analysed across eight consecutive seven-day periods. All 42,000 assigned customers were retained in the analysis, including customers with zero Night orders.

| Week | Control orders/user | Free Delivery orders/user | Frequency lift |
|---|---:|---:|---:|
| 1 | 0.0667 | 0.0934 | +40.08% |
| 2 | 0.0789 | 0.1003 | +27.19% |
| 3 | 0.0851 | 0.0954 | +12.05% |
| 4 | 0.0790 | 0.0904 | +14.42% |
| 5 | 0.0801 | 0.0883 | +10.19% |
| 6 | 0.0815 | 0.0917 | +12.51% |
| 7 | 0.0819 | 0.0880 | +7.47% |
| 8 | 0.0843 | 0.0842 | -0.03% |

**Statistical validation:** Weekly Welch's t-tests were performed on customer-level Night orders per assigned user, including zero-order customers. Eight weekly comparisons were made, so the Bonferroni-adjusted significance threshold was 0.00625.

Weeks 1, 2, 3, 4 and 6 remained statistically significant after this correction. Week 5 was not significant after correction; Weeks 7 and 8 were also not statistically significant.

Week 1 showed the strongest observed lift (+40.08%). The lift declined over subsequent weeks and was effectively zero by Week 8 (-0.03%). This pattern is consistent with a decaying treatment effect, but it does not establish that customer novelty was the cause.

**Business interpretation:** Free Delivery appears to have generated a strong initial increase in Night-order frequency, but the observed effect weakened over time. The business should not assume that the initial uplift will persist. Longer-duration testing and contribution-margin monitoring are recommended before scaling the offer.

\- Contribution comparisons should be interpreted alongside the fixed-cost allocation methodology.



\# 7. Dashboard and Monitoring (M5)



The project includes a deployed Streamlit dashboard.



\*\*Public dashboard:\*\*

https://zippto-night-owl-6ujkt8vjcfyxhozvwpslzo.streamlit.app/



\*\*Source repository:\*\*

https://github.com/Ashitsrivastava/Zippto-Night-Owl



The dashboard provides an interactive view of the cleaned business dataset and analytical results.



Recommended operating KPIs for ongoing monitoring:



\- Delivered orders.

\- GMV and net GMV.

\- Average order value.

\- Contribution per order.

\- Night versus Day performance.

\- Repeat customer rate.

\- On-time delivery percentage.

\- Refund rate.

\- City-level profitability.

\- Experiment group performance.



Recommended dashboard filters:



\- City.

\- Hour band.

\- Week.

\- Experiment group.



The dashboard should be used as an operational monitoring tool, not as a substitute for the underlying SQL and Python calculations.



\# 8. AI Usage and Validation (M7)



AI assistance was used during the project to support:



\- Understanding the business problem and analytical requirements.

\- Structuring SQL queries and Python scripts.

\- Identifying potential data-quality issues.

\- Improving query efficiency.

\- Reviewing contribution-margin calculations.

\- Interpreting statistical test results.

\- Organizing project documentation.



\## How AI-generated work was checked



AI-generated outputs were not accepted without validation.



Validation methods included:



1\. Comparing raw row counts with cleaned row counts.

2\. Checking unique order IDs and duplicate removal.

3\. Validating city normalization.

4\. Checking timestamp conversion and Night-hour classification.

5\. Matching refund rows to original delivered orders.

6\. Recomputing contribution from the provided cost assumptions.

7\. Comparing SQL outputs with independent Python calculations.

8\. Testing final SQL statements against the SQLite database.



\## Example of an AI mistake caught during validation



An early contribution calculation treated GMV too much like revenue and did not correctly account for the 22% gross margin, packaging cost and fixed Night store costs.



This produced an incorrect profitability estimate.



The calculation was corrected to:



`0.22 × (GMV − Discount) + Delivery Fee − Rider Cost − Packaging Cost − Allocated Night Store Cost`



The corrected result showed negative Night contribution of ₹25.62 per order.



This demonstrates why AI-generated code and analytical conclusions must be independently checked.



\# 9. Business Recommendations



\## Recommendation 1: Avoid universal free Night delivery



The experiment increased Night order frequency but showed weaker contribution per assigned customer.



Do not expand the promotion without a new profitability-focused experiment.



\## Recommendation 2: Prioritize Hyderabad and Gurugram



These cities have the weakest Night contribution per order.



Review store-level demand, rider utilization, delivery distance and operational costs.



\## Recommendation 3: Improve Night order economics



Potential actions:



\- Test minimum basket values for free delivery.

\- Introduce targeted promotions rather than universal discounts.

\- Improve delivery-fee realization.

\- Increase order density around enabled stores.

\- Review store-night staffing and operating costs.



\## Recommendation 4: Monitor customer quality, not just order volume



Track repeat orders, refund rates, AOV and contribution per customer together.



\## Recommendation 5: Run a follow-up experiment



Test targeted free delivery or basket-value thresholds.



Measure:



\- Night orders per assigned user.

\- Contribution per assigned user.

\- Refund rate.

\- Average order value.

\- Repeat behaviour.

\- Weekly treatment effects.



\# 10. Limitations and Further Work



The current analysis has several limitations:



1\.Weekly treatment-effect analysis is complete. The observed Night-order frequency lift declined from +40.08% in Week 1 to -0.03% in Week 8. This suggests that the initial uplift weakened over time, although the analysis does not establish novelty as the cause.

2\. Fixed Night store costs are allocated using the stated store-night cost methodology; store-level order-density analysis can improve cost attribution.

3\. The experiment contribution estimate depends on the fixed-cost allocation approach.

4\. A longer post-launch observation period would improve confidence in sustained customer behaviour.

5\. A four-week demand forecast and natural-language Ask-the-Data interface remain potential extensions.



\# 11. Final Conclusion



Zippto's Night delivery service demonstrates customer demand and strong repeat behaviour. The free-delivery experiment also shows a statistically significant increase in Night order frequency.



However, Night delivery currently loses money at the contribution level after fixed store costs.



The appropriate business decision is not to maximize Night orders at any cost. It is to improve the economics of Night operations and then retest targeted incentives.



\*\*Final decision: Continue evaluating Night delivery selectively, prioritize city-level cost optimization, and avoid a universal free-delivery rollout until contribution becomes sustainable.\*\*



\---



\*\*Project:\*\* Zippto Night Owl

\*\*Deliverable:\*\* Data Quality, Business KPI, Unit Economics, Experiment Analysis and Dashboard

\*\*Repository:\*\* https://github.com/Ashitsrivastava/Zippto-Night-Owl/

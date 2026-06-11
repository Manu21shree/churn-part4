# Monitoring Plan & Responsible Use
## D2C Churn Scoring API — Post-Deployment Guide

---

## 1. What to Monitor After Deployment

### 1.1 Data Drift
Data drift means the incoming customer data starts looking 
different from the data the model was trained on.

**What to track:**
- Average `recency_days` of incoming requests — if this 
  increases significantly it means customers are generally 
  becoming less active and the model's baseline is shifting
- Distribution of `sessions_30d` — if web traffic patterns 
  change due to app updates or seasonal effects, this feature 
  will drift
- Average `monetary_180d` — if pricing or product mix changes, 
  spending patterns will shift

**How to track it:**
- Log every incoming request to a database
- Every week compare the mean and standard deviation of key 
  features against the training data distribution
- If any feature drifts more than 2 standard deviations from 
  training mean, raise an alert

**Trigger:** If more than 3 features show significant drift 
in the same week, schedule a model retraining.

---

### 1.2 Prediction Distribution

**What to track:**
- What percentage of customers are being predicted as high 
  risk each week
- If this percentage suddenly jumps from 47% to 70%, 
  something has changed — either in the data or the model
- Track the distribution of churn probabilities — it should 
  roughly match the training distribution

**How to track it:**
- Log every prediction with its probability and risk level
- Plot weekly histogram of churn probabilities
- Alert if predicted churn rate changes by more than 10 
  percentage points week over week

**Trigger:** Sudden spike or drop in predicted churn rate 
triggers manual review before any campaigns are launched.

---

### 1.3 Business Outcomes

**What to track:**
- Of customers predicted as high risk who received a 
  retention campaign, how many actually churned?
- Of customers predicted as low risk who received no 
  campaign, how many actually churned?
- This measures real-world recall and precision on live data

**How to track it:**
- Every 30 days compare model predictions against actual 
  purchase behaviour in the following 60 days
- Calculate live recall, precision, and F1 on this data
- Compare against test set benchmark: recall=0.869, 
  precision=0.768, ROC-AUC=0.880

**Trigger:** If live recall drops below 0.80 or ROC-AUC 
drops below 0.85, retrain the model immediately.

---

### 1.4 API Errors

**What to track:**
- HTTP 422 errors — invalid input being sent by the CRM 
  system, indicates a schema mismatch
- HTTP 500 errors — internal server errors, indicates 
  a model or code problem
- Response time — API should respond in under 200ms 
  for single predictions

**How to track it:**
- Log all requests with status code and response time
- Set up alerts for error rate above 1% of requests
- Alert if average response time exceeds 500ms

**Trigger:** More than 10 errors in one hour triggers 
an immediate investigation.

---

### 1.5 Retraining Triggers

Retrain the model when any of the following occur:

| Trigger | Threshold |
|---|---|
| Live recall drops | Below 0.80 |
| Live ROC-AUC drops | Below 0.85 |
| Feature drift | 3+ features beyond 2 std dev |
| Predicted churn rate changes | More than 10pp week over week |
| Time elapsed | Every 30 days regardless |
| Major business event | New product launch, pricing change, app redesign |

---

## 2. Responsible Use Guidelines

### 2.1 How the Retention Team SHOULD Use This API

- Use predictions to **prioritise** which customers to 
  contact first, not as the only input for decisions
- Focus campaign budget on high and medium risk customers 
  as identified by the model
- Use the `risk_explanation` field to personalise the 
  campaign message — a customer flagged for high return 
  rate needs a different message than one flagged for 
  low session activity
- Combine model output with human judgment for high value 
  customers (monetary above ₹2,000) — always review 
  their full profile before deciding
- Track which interventions worked and feed that back 
  into future model improvements

### 2.2 How the Retention Team Should NOT Use This API

- Do not use predictions to **permanently remove** 
  customers from all communications — a dormant customer 
  today may return tomorrow
- Do not use the model output as the sole reason to 
  offer deep discounts — this trains customers to wait 
  for deals and erodes margin
- Do not treat low risk predictions as a guarantee — 
  22 false negatives on the test set show that even 
  healthy-looking customers can churn
- Do not run campaigns during major sale events like 
  Diwali or end-of-season sales using this model — 
  purchase patterns during sales are abnormal and 
  predictions will be unreliable
- Do not share individual customer churn scores 
  externally — this data is for internal retention 
  use only

### 2.3 Fairness Considerations

- The model uses `city_tier` and `age_group` as features. 
  Monitor whether customers from Tier 3 cities or older 
  age groups are being systematically excluded from 
  retention campaigns due to model predictions
- If a demographic segment shows disproportionately 
  high predicted churn, investigate whether this 
  reflects a real service gap rather than a model bias
- Retention campaigns should be accessible to all 
  customer segments — do not let model scores create 
  a two-tier service experience

### 2.4 Data Privacy

- The API processes customer behavioural data including 
  purchase history, browsing activity, and support 
  interactions
- All data must be handled in compliance with applicable 
  data protection regulations
- Customer data sent to the API must not be logged 
  in plain text in production — use anonymised IDs only
- Customers should be informed that their data is used 
  for personalised retention decisions

---

## 3. Summary Dashboard (Recommended)

Track these metrics weekly in a simple dashboard:

| Metric | Target | Alert Threshold |
|---|---|---|
| Live Recall | >= 0.85 | < 0.80 |
| Live Precision | >= 0.75 | < 0.65 |
| Predicted churn rate | ~47% | Change > 10pp |
| API error rate | < 0.5% | > 1% |
| Avg response time | < 200ms | > 500ms |
| Feature drift alerts | 0 | >= 3 features |

---

*This monitoring plan is based on the model trained on the 
2025-09-30 snapshot. Thresholds should be reviewed after 
the first 30 days of live deployment.*
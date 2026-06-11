# Part 4: FastAPI Churn Scoring Service
## D2C Customer Churn Intelligence & Retention

---

## Overview

This repository contains Part 4 of the D2C Customer Churn Capstone 
project. It exposes a churn prediction model as a REST API using 
FastAPI. The CRM team can send customer features to the API and 
receive churn probability, predicted class, risk level, and a 
plain-English explanation.

**Model:** Random Forest Classifier  
**Threshold:** 0.4  
**Endpoints:** /health, /predict, /batch_predict  

---

## Repository Structure
churn-part4/
├── app/
│   └── main.py            ← FastAPI application
├── tests/
│   └── test_api.py        ← API test cases
├── data/                  ← CSV files (download link below)
├── model.pkl              ← Pre-trained model
├── train_model.py         ← Script to retrain model from scratch
├── monitoring_plan.md     ← Monitoring and responsible use guide
├── README.md              ← This file
└── requirements.txt       ← Python dependencies

---

## Setup Instructions

**1. Clone the repository**
```bash
git clone https://github.com/Manu21shree/churn-part4.git
cd churn-part4
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Add the data (only needed if retraining)**

Download all CSV files from the course-provided Google Drive 
link and place them in the `data/` folder.

**4. Optional: Retrain model from scratch**
```bash
python train_model.py
```

---

## Running the API

```bash
uvicorn app.main:app --reload
```

The API will start at `http://127.0.0.1:8000`

To view the interactive API docs open:
http://127.0.0.1:8000/docs

---

## Endpoints

### GET /health
Check if the API is running.

**Request:**
```bash
curl http://127.0.0.1:8000/health
```

**Response:**
```json
{
  "status": "ok",
  "model": "D2C Churn Model v1.0"
}
```

---

### POST /predict
Get churn prediction for a single customer.

**Sample Request:**
```bash
curl -X POST http://127.0.0.1:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "recency_days": 151,
    "frequency_180d": 1,
    "monetary_180d": 729.0,
    "return_rate_180d": 0.0,
    "avg_discount_pct_180d": 0.35,
    "avg_rating_180d": 3.0,
    "category_diversity_180d": 1,
    "ticket_count_90d": 0,
    "negative_ticket_rate_90d": 0.0,
    "avg_resolution_hours_90d": 0.0,
    "days_since_signup": 300,
    "sessions_30d": 0,
    "product_views_30d": 0,
    "cart_adds_30d": 0,
    "wishlist_adds_30d": 0,
    "abandoned_carts_30d": 0,
    "email_opens_30d": 0,
    "campaign_clicks_30d": 0,
    "last_visit_days_ago": 151,
    "city_tier": 1,
    "age_group": 1,
    "acquisition_channel": 2,
    "loyalty_tier": 0,
    "preferred_category": 3,
    "marketing_consent": 1
  }'
```

**Sample Response:**
```json
{
  "churn_probability": 0.847,
  "predicted_class": 1,
  "risk_level": "high",
  "risk_explanation": "Elevated churn risk due to: no purchase in over 90 days, low website activity in last 30 days, low purchase frequency."
}
```

---

### POST /batch_predict
Get churn predictions for multiple customers at once.

**Sample Request:**
```bash
curl -X POST http://127.0.0.1:8000/batch_predict \
  -H "Content-Type: application/json" \
  -d '[
    {
      "recency_days": 151,
      "frequency_180d": 1,
      "monetary_180d": 729.0,
      "return_rate_180d": 0.0,
      "avg_discount_pct_180d": 0.35,
      "avg_rating_180d": 3.0,
      "category_diversity_180d": 1,
      "ticket_count_90d": 0,
      "negative_ticket_rate_90d": 0.0,
      "avg_resolution_hours_90d": 0.0,
      "days_since_signup": 300,
      "sessions_30d": 0,
      "product_views_30d": 0,
      "cart_adds_30d": 0,
      "wishlist_adds_30d": 0,
      "abandoned_carts_30d": 0,
      "email_opens_30d": 0,
      "campaign_clicks_30d": 0,
      "last_visit_days_ago": 151,
      "city_tier": 1,
      "age_group": 1,
      "acquisition_channel": 2,
      "loyalty_tier": 0,
      "preferred_category": 3,
      "marketing_consent": 1
    },
    {
      "recency_days": 5,
      "frequency_180d": 5,
      "monetary_180d": 3500.0,
      "return_rate_180d": 0.0,
      "avg_discount_pct_180d": 0.15,
      "avg_rating_180d": 4.5,
      "category_diversity_180d": 3,
      "ticket_count_90d": 0,
      "negative_ticket_rate_90d": 0.0,
      "avg_resolution_hours_90d": 0.0,
      "days_since_signup": 400,
      "sessions_30d": 15,
      "product_views_30d": 40,
      "cart_adds_30d": 5,
      "wishlist_adds_30d": 3,
      "abandoned_carts_30d": 1,
      "email_opens_30d": 4,
      "campaign_clicks_30d": 2,
      "last_visit_days_ago": 1,
      "city_tier": 0,
      "age_group": 2,
      "acquisition_channel": 4,
      "loyalty_tier": 2,
      "preferred_category": 1,
      "marketing_consent": 1
    }
  ]'
```

**Sample Response:**
```json
{
  "total_customers": 2,
  "predictions": [
    {
      "customer_index": 0,
      "churn_probability": 0.847,
      "predicted_class": 1,
      "risk_level": "high",
      "risk_explanation": "Elevated churn risk due to: no purchase in over 90 days, low website activity in last 30 days, low purchase frequency."
    },
    {
      "customer_index": 1,
      "churn_probability": 0.124,
      "predicted_class": 0,
      "risk_level": "low",
      "risk_explanation": "Customer shows healthy engagement across all signals."
    }
  ]
}
```

---

## Running Tests

```bash
python tests/test_api.py
```

Or with pytest:
```bash
pytest tests/test_api.py -v
```

Expected output:
✓ Test 1 passed: Health check returns ok
✓ Test 2 passed: High risk customer → probability=0.847, risk=high
✓ Test 3 passed: Low risk customer → probability=0.124, risk=low
✓ Test 4 passed: Invalid input correctly rejected with 422 error
✓ Test 5 passed: Batch predict returned 2 predictions
✓ Test 6 passed: Empty batch correctly rejected with 400 error

---

## Loading the Model

```python
import pickle

with open('model.pkl', 'rb') as f:
    model = pickle.load(f)

predictions = model.predict(X_new)
probabilities = model.predict_proba(X_new)[:, 1]
```

---

## Model Notes

- Model trained on `rfm_modeling_snapshot.csv` snapshot 
  dated 2025-09-30
- All features use only pre-snapshot data — no leakage
- Decision threshold set to 0.4 to maximise recall
- Retrain monthly or when live recall drops below 0.80
- See `monitoring_plan.md` for full monitoring guide

---

## Requirements

- Python 3.10+
- fastapi
- uvicorn
- pydantic
- scikit-learn
- pandas
- numpy
- httpx
- pytest
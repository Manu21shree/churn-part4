from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List
import pickle
import numpy as np
import os


# Load model once when app starts
MODEL_PATH = os.path.join(os.path.dirname(__file__), '..', 'model.pkl')

with open(MODEL_PATH, 'rb') as f:
    model = pickle.load(f)


# Create FastAPI app
app = FastAPI(
    title="D2C Churn Scoring API",
    description="Predicts customer churn probability for retention decisions",
    version="1.0.0"
)


# Input schema using Pydantic
class CustomerFeatures(BaseModel):
    recency_days:              float = Field(..., ge=0)
    frequency_180d:            float = Field(..., ge=0)
    monetary_180d:             float = Field(..., ge=0)
    return_rate_180d:          float = Field(..., ge=0, le=1)
    avg_discount_pct_180d:     float = Field(..., ge=0, le=1)
    avg_rating_180d:           float = Field(3.0, ge=1, le=5)
    category_diversity_180d:   float = Field(..., ge=0)
    ticket_count_90d:          float = Field(..., ge=0)
    negative_ticket_rate_90d:  float = Field(..., ge=0, le=1)
    avg_resolution_hours_90d:  float = Field(..., ge=0)
    days_since_signup:         float = Field(..., ge=0)
    sessions_30d:              float = Field(..., ge=0)
    product_views_30d:         float = Field(..., ge=0)
    cart_adds_30d:             float = Field(..., ge=0)
    wishlist_adds_30d:         float = Field(..., ge=0)
    abandoned_carts_30d:       float = Field(..., ge=0)
    email_opens_30d:           float = Field(..., ge=0)
    campaign_clicks_30d:       float = Field(..., ge=0)
    last_visit_days_ago:       float = Field(..., ge=0)
    city_tier:                 int   = Field(..., ge=0, le=2)
    age_group:                 int   = Field(..., ge=0, le=3)
    acquisition_channel:       int   = Field(..., ge=0, le=5)
    loyalty_tier:              int   = Field(..., ge=0, le=3)
    preferred_category:        int   = Field(..., ge=0, le=5)
    marketing_consent:         int   = Field(..., ge=0, le=1)


# Helper: build risk explanation
def get_risk_explanation(features: CustomerFeatures, probability: float) -> str:
    reasons = []

    if features.recency_days > 90:
        reasons.append("no purchase in over 90 days")
    if features.sessions_30d < 3:
        reasons.append("low website activity in last 30 days")
    if features.return_rate_180d > 0.15:
        reasons.append("high product return rate")
    if features.ticket_count_90d >= 3:
        reasons.append("multiple support complaints")
    if features.avg_discount_pct_180d > 0.4:
        reasons.append("discount-dependent buying pattern")
    if features.frequency_180d < 2:
        reasons.append("low purchase frequency")

    if not reasons:
        if probability >= 0.4:
            return "Borderline churn risk based on combined behavioural signals."
        return "Customer shows healthy engagement across all signals."

    return "Elevated churn risk due to: " + ", ".join(reasons) + "."


# Helper: get risk level
def get_risk_level(probability: float) -> str:
    if probability >= 0.7:
        return "high"
    elif probability >= 0.4:
        return "medium"
    else:
        return "low"


# Endpoint 1: Health Check
@app.get("/health")
def health_check():
    return {"status": "ok", "model": "D2C Churn Model v1.0"}


# Endpoint 2: Single Prediction
@app.post("/predict")
def predict(customer: CustomerFeatures):
    try:
        features = np.array([[
            customer.recency_days,
            customer.frequency_180d,
            customer.monetary_180d,
            customer.return_rate_180d,
            customer.avg_discount_pct_180d,
            customer.avg_rating_180d,
            customer.category_diversity_180d,
            customer.ticket_count_90d,
            customer.negative_ticket_rate_90d,
            customer.avg_resolution_hours_90d,
            customer.days_since_signup,
            customer.sessions_30d,
            customer.product_views_30d,
            customer.cart_adds_30d,
            customer.wishlist_adds_30d,
            customer.abandoned_carts_30d,
            customer.email_opens_30d,
            customer.campaign_clicks_30d,
            customer.last_visit_days_ago,
            customer.city_tier,
            customer.age_group,
            customer.acquisition_channel,
            customer.loyalty_tier,
            customer.preferred_category,
            customer.marketing_consent
        ]])

        probability = float(model.predict_proba(features)[0][1])
        predicted_class = 1 if probability >= 0.4 else 0

        return {
            "churn_probability": round(probability, 3),
            "predicted_class":   predicted_class,
            "risk_level":        get_risk_level(probability),
            "risk_explanation":  get_risk_explanation(customer, probability)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Endpoint 3: Batch Prediction
@app.post("/batch_predict")
def batch_predict(customers: List[CustomerFeatures]):
    if len(customers) == 0:
        raise HTTPException(status_code=400, detail="Customer list cannot be empty")
    if len(customers) > 1000:
        raise HTTPException(status_code=400, detail="Batch size cannot exceed 1000")

    results = []
    for i, customer in enumerate(customers):
        features = np.array([[
            customer.recency_days,
            customer.frequency_180d,
            customer.monetary_180d,
            customer.return_rate_180d,
            customer.avg_discount_pct_180d,
            customer.avg_rating_180d,
            customer.category_diversity_180d,
            customer.ticket_count_90d,
            customer.negative_ticket_rate_90d,
            customer.avg_resolution_hours_90d,
            customer.days_since_signup,
            customer.sessions_30d,
            customer.product_views_30d,
            customer.cart_adds_30d,
            customer.wishlist_adds_30d,
            customer.abandoned_carts_30d,
            customer.email_opens_30d,
            customer.campaign_clicks_30d,
            customer.last_visit_days_ago,
            customer.city_tier,
            customer.age_group,
            customer.acquisition_channel,
            customer.loyalty_tier,
            customer.preferred_category,
            customer.marketing_consent
        ]])

        probability = float(model.predict_proba(features)[0][1])
        predicted_class = 1 if probability >= 0.4 else 0

        results.append({
            "customer_index":    i,
            "churn_probability": round(probability, 3),
            "predicted_class":   predicted_class,
            "risk_level":        get_risk_level(probability),
            "risk_explanation":  get_risk_explanation(customer, probability)
        })

    return {"total_customers": len(customers), "predictions": results}
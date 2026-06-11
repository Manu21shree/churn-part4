from fastapi.testclient import TestClient
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'app'))

from main import app

client = TestClient(app)

# High risk customer
high_risk_customer = {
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
}

# Low risk customer
low_risk_customer = {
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

# Invalid customer
invalid_customer = {
    "recency_days": -10,
    "frequency_180d": 1,
    "monetary_180d": 500.0,
    "return_rate_180d": 0.0,
    "avg_discount_pct_180d": 0.2,
    "avg_rating_180d": 3.0,
    "category_diversity_180d": 1,
    "ticket_count_90d": 0,
    "negative_ticket_rate_90d": 0.0,
    "avg_resolution_hours_90d": 0.0,
    "days_since_signup": 100,
    "sessions_30d": 2,
    "product_views_30d": 5,
    "cart_adds_30d": 1,
    "wishlist_adds_30d": 0,
    "abandoned_carts_30d": 0,
    "email_opens_30d": 1,
    "campaign_clicks_30d": 0,
    "last_visit_days_ago": 5,
    "city_tier": 1,
    "age_group": 1,
    "acquisition_channel": 2,
    "loyalty_tier": 0,
    "preferred_category": 2,
    "marketing_consent": 1
}


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    print("Test 1 passed: Health check returns ok")


def test_predict_high_risk():
    response = client.post("/predict", json=high_risk_customer)
    assert response.status_code == 200
    data = response.json()
    assert "churn_probability" in data
    assert "predicted_class" in data
    assert "risk_level" in data
    assert "risk_explanation" in data
    assert 0.0 <= data["churn_probability"] <= 1.0
    assert data["predicted_class"] in [0, 1]
    assert data["risk_level"] in ["low", "medium", "high"]
    print(f"Test 2 passed: High risk customer → probability={data['churn_probability']}, risk={data['risk_level']}")


def test_predict_low_risk():
    response = client.post("/predict", json=low_risk_customer)
    assert response.status_code == 200
    data = response.json()
    assert 0.0 <= data["churn_probability"] <= 1.0
    assert data["predicted_class"] in [0, 1]
    print(f"Test 3 passed: Low risk customer → probability={data['churn_probability']}, risk={data['risk_level']}")


def test_invalid_input():
    response = client.post("/predict", json=invalid_customer)
    assert response.status_code == 422
    print("Test 4 passed: Invalid input correctly rejected with 422 error")


def test_batch_predict():
    batch = [high_risk_customer, low_risk_customer]
    response = client.post("/batch_predict", json=batch)
    assert response.status_code == 200
    data = response.json()
    assert data["total_customers"] == 2
    assert len(data["predictions"]) == 2
    print(f"Test 5 passed: Batch predict returned {data['total_customers']} predictions")


def test_empty_batch():
    response = client.post("/batch_predict", json=[])
    assert response.status_code == 400
    print("Test 6 passed: Empty batch correctly rejected with 400 error")


if __name__ == "__main__":
    print("\n=== Running API Tests ===\n")
    test_health_check()
    test_predict_high_risk()
    test_predict_low_risk()
    test_invalid_input()
    test_batch_predict()
    test_empty_batch()
    print("\n=== All tests passed! ===")
from app.ml import predict_level

def test_predict_level_returns_known_class():
    result = predict_level({"Grammar": 90, "Tense": 90, "Spelling": 90, "Proverbs": 90, "Reading": 90})
    assert result in {"Beginner", "Elementary", "Intermediate", "Upper-Intermediate", "Advanced"}

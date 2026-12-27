import joblib
import pandas as pd

# Load the saved model
model = joblib.load("fake_job_post_detector_model.pkl")

# Sample job posting
sample = pd.DataFrame([{
    "text": "We are hiring a Python developer. "
            "Candidates should know Python and SQL.",
    "employment_type": "Full-time",
    "required_experience": "Entry level",
    "required_education": "Bachelor's Degree",
    "telecommuting": 0,
    "has_company_logo": 1,
    "has_questions": 1
}])

# Make prediction
prediction = model.predict(sample)[0]
probability = model.predict_proba(sample)[0]

print("Prediction:", prediction)
print("Class probabilities:", probability)
print("Fraud probability:", probability[list(model.classes_).index(1)])
import pickle
import numpy as np
import os

# Ensure the files exist
if not os.path.exists('predictions/model.pkl') or not os.path.exists('predictions/scaler.pkl'):
    print("❌ Error: Saved model components not found in predictions/ folder.")
    exit()

# Load the binaries
with open('predictions/scaler.pkl', 'rb') as f:
    scaler = pickle.load(f)
with open('predictions/model.pkl', 'rb') as f:
    model = pickle.load(f)

# Mock input data: [Age, BMI, Blood Pressure, Glucose, Heart Rate, Smoking(0/1), Family History(0/1)]
mock_patient = np.array([[45, 28.5, 130, 95, 72, 1, 1]])

# Process and predict
scaled_patient = scaler.transform(mock_patient)
prediction = model.predict(scaled_patient)

print("\n🚀 Testing ML Model Pipeline...")
print(f"Prediction Result (0=Normal, 1=Elevated): {prediction[0]}")
print("⚠️ Decision Support Only — Not a medical diagnosis.\n")

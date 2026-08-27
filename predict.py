import pickle
import numpy as np
import os

# Check files
model_path = os.path.join('predictions', 'model.pkl')
scaler_path = os.path.join('predictions', 'scaler.pkl')

if not os.path.exists(model_path) or not os.path.exists(scaler_path):
    print("❌ Error: Missing files in predictions/ folder.")
    exit()

# Load and test
with open(scaler_path, 'rb') as f:
    scaler = pickle.load(f)
with open(model_path, 'rb') as f:
    model = pickle.load(f)

# Test patient: [Age, BMI, BP, Glucose, HR, Smoking, FamilyHistory]
mock_patient = np.array([[45, 28.5, 130, 95, 72, 1, 1]])
scaled_patient = scaler.transform(mock_patient)
prediction = model.predict(scaled_patient)

print("\n🚀 Testing ML Model Pipeline...")
print(f"Prediction Result (0=Normal, 1=Elevated): {prediction[0]}")
print("⚠️ Decision Support Only — Not a medical diagnosis.\n")

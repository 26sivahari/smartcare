import os
import pickle
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

print("🔄 Loading raw historical patient metrics...")

# Individual lists defined purely as plain variables so they cannot be stripped
age_list = [45, 22, 63, 34, 55, 28, 71, 40]
bmi_list = [28.4, 21.0, 33.1, 24.5, 29.0, 22.1, 31.5, 26.0]
bp_list = [135, 110, 150, 120, 140, 115, 160, 125]
glucose_list = [105, 85, 140, 95, 115, 90, 180, 100]
hr_list = [72, 65, 82, 70, 75, 68, 88, 74]
smoking_list = [1, 0, 1, 0, 1, 0, 1, 0]
history_list = [1, 0, 1, 0, 1, 0, 1, 0]
label_list = [1, 0, 1, 0, 1, 0, 1, 0]

data = {
    "age": age_list,
    "bmi": bmi_list,
    "blood_pressure": bp_list,
    "glucose": glucose_list,
    "heart_rate": hr_list,
    "smoking": smoking_list,
    "family_history": history_list,
    "risk_label": label_list
}

df = pd.DataFrame(data)
X = df.drop(columns=["risk_label"])  # Input variables
y = df["risk_label"]                 # Target output answers

print("🔄 Normalizing continuous tracking ranges...")
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

print("🔄 Training Decision Support Logistic Classifier model...")
model = LogisticRegression()
model.fit(X_scaled, y)

print("🔄 Writing frozen asset binaries directly to the predictions folder...")
TARGET_FOLDER = "predictions"
os.makedirs(TARGET_FOLDER, exist_ok=True)

with open(os.path.join(TARGET_FOLDER, "model.pkl"), "wb") as f:
    pickle.dump(model, f)

with open(os.path.join(TARGET_FOLDER, "scaler.pkl"), "wb") as f:
    pickle.dump(scaler, f)

print("🎉 Success! 'model.pkl' and 'scaler.pkl' are built and saved inside predictions/ folder.")

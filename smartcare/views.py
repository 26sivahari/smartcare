import os
import pickle
import numpy as np
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings

# Paths to your saved binaries relative to your project root
# (Adjust the path if your 'predictions' folder is outside the smartcare inner app folder)
BASE_DIR = settings.BASE_DIR
SCALER_PATH = os.path.join(BASE_DIR, 'predictions', 'scaler.pkl')
MODEL_PATH = os.path.join(BASE_DIR, 'predictions', 'model.pkl')

# Load the ML assets once when the server boots
try:
    with open(SCALER_PATH, 'rb') as f:
        scaler = pickle.load(f)
    with open(MODEL_PATH, 'rb') as f:
        model = pickle.load(f)
except Exception as e:
    print(f"❌ Error loading ML model/scaler binaries: {e}")
    scaler, model = None, None

@csrf_exempt  # Allows testing without setting up CSRF tokens right now
def predict_health_risk(request):
    if request.method != 'POST':
        return JsonResponse({"status": "error", "message": "Only POST requests allowed"}, status=405)
    
    if not model or not scaler:
        return JsonResponse({"status": "error", "message": "ML assets are not loaded on server"}, status=500)

    try:
        # Parse the JSON payload sent from your web page
        data = json.loads(request.body)
        
        # Structure features in the precise array order expected by the model
        patient_features = np.array([[
            float(data['age']),
            float(data['bmi']),
            float(data['bp']),
            float(data['glucose']),
            float(data['hr']),
            float(data['smoking']),
            float(data['family_history'])
        ]])
        
        # Scale and predict
        scaled_features = scaler.transform(patient_features)
        prediction = int(model.predict(scaled_features))
        
        # Map output to user-friendly classification
        result_text = "Elevated Risk" if prediction == 1 else "Normal Risk"
        
        return JsonResponse({
            "status": "success",
            "prediction": prediction,
            "risk_evaluation": result_text,
            "notice": "Decision Support Only — Not a clinical medical diagnosis."
        })
        
    except (ValueError, KeyError) as e:
        return JsonResponse({"status": "error", "message": f"Missing or invalid fields: {str(e)}"}, status=400)
    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=500)

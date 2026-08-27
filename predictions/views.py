import os
import json
import pickle
import numpy as np
import pandas as pd  # ➕ Added to remove feature name warnings
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

# Global memory slots for assets
model = None
scaler = None

def load_ml_assets():
    """ Safely load the binary assets into runtime memory """
    global model, scaler
    if model is not None and scaler is not None:
        return True
        
    try:
        model_path = os.path.join(settings.BASE_DIR, 'predictions', 'model.pkl')
        scaler_path = os.path.join(settings.BASE_DIR, 'predictions', 'scaler.pkl')
        
        with open(model_path, 'rb') as f:
            model = pickle.load(f)
        with open(scaler_path, 'rb') as f:
            scaler = pickle.load(f)
        return True
    except Exception as e:
        print(f"❌ ML Asset Load Failure: {e}")
        return False

@csrf_exempt
def predict_health_risk(request):
    """
    Main machine learning prediction engine function.
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'Only POST method is allowed'}, status=405)
        
    # Lazy load and verify assets are present
    if not load_ml_assets():
        return JsonResponse({
            'error': 'ML models are missing. You must run python train.py first to create them.'
        }, status=503)

    try:
        # Read the incoming JSON data from the user
        body = json.loads(request.body)
        
        # 🔄 FIXED: Format as a Pandas DataFrame with exact column names 
        # to silence the 'StandardScaler fitted with feature names' warning.
        raw_features = pd.DataFrame([{
            'age': float(body['age']),
            'bmi': float(body['bmi']),
            'blood_pressure': float(body['blood_pressure']),
            'glucose': float(body['glucose']),
            'heart_rate': float(body['heart_rate']),
            'smoking': int(body['smoking']),
            'family_history': int(body['family_history'])
        }])
        
        # Transform features using the saved scaler
        scaled_features = scaler.transform(raw_features)
        
        # Calculate risk probability
        probabilities = model.predict_proba(scaled_features)
        elevated_probability = float(probabilities[0][1])
        
        # Evaluate risk category
        risk_tier = "Elevated" if elevated_probability >= 0.5 else "Normal"
        
        return JsonResponse({
            "estimated_risk": risk_tier,
            "risk_score": f"{round(elevated_probability * 100, 2)}%",
            "classification_nature": "DECISION SUPPORT ONLY",
            "medical_disclaimer": "Notice: This system outputs statistical decision support information only. It does not replace a professional clinical diagnosis."
        })

    except (KeyError, ValueError, TypeError) as e:
        return JsonResponse({'error': f'Invalid or missing parameters: {str(e)}'}, status=400)
    except Exception as e:
        return JsonResponse({'error': f'Internal Server Error: {str(e)}'}, status=500)
from django.shortcuts import render

def risk_form_view(request):
    """Renders the front-end form page for the ML model."""
    return render(request, 'predictions/predict.html')

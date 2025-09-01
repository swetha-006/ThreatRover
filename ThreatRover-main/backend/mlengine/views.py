import pickle
import numpy as np
from django.shortcuts import render
from django.contrib.auth.decorators import login_required

import joblib

# Load the trained model
model = joblib.load("mlengine/ml_model.pkl")
scaler = joblib.load("mlengine/scaler.pkl")



@login_required
def anomaly_checker(request):
    result = None
    if request.method == 'POST':
        try:
            # Extract features from form
            raw = request.POST.get('features')  # e.g., "1200,300,60"
            features = [float(x.strip()) for x in raw.split(',')]

            # Scale input
            scaled = scaler.transform([features])

            # Predict
            prediction = model.predict(scaled)[0]
            is_anomaly = prediction == -1
            severity = calculate_severity(features)

            result = {
                'anomaly': is_anomaly,
                'severity': severity,
                'features': features
            }
        except Exception as e:
            result = {'error': str(e)}

    return render(request, 'anomaly_checker.html', {'result': result})

def calculate_severity(features):
    score = np.mean(np.abs(features))
    if score > 2000:
        return 'critical'
    elif score > 1000:
        return 'high'
    elif score > 500:
        return 'medium'
    else:
        return 'low'
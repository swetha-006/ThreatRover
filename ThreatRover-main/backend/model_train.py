import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import joblib
import os

# Load the dataset
df = pd.read_csv("C:/Users/HP/Downloads/telesurgery_cybersecurity_dataset.csv")  # Update filename if needed

# Preview and clean
print("Initial columns:", df.columns.tolist())
df = df.dropna()

# Select numeric features only
numeric_df = df.select_dtypes(include=['int64', 'float64'])

# Optional: Normalize numeric features
scaler = StandardScaler()
scaled_df = scaler.fit_transform(numeric_df)

# Train Isolation Forest
model = IsolationForest(contamination=0.05, random_state=42)
model.fit(scaled_df)

import os

# Define save paths
model_path = os.path.join("mlengine", "ml_model.pkl")
scaler_path = os.path.join("mlengine", "scaler.pkl")

# Save model and scaler
joblib.dump(model, model_path)
joblib.dump(scaler, scaler_path)

print(f"✅ Model saved to {model_path}")
print(f"✅ Scaler saved to {scaler_path}")
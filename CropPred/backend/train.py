import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
import joblib
import os
from tqdm import tqdm

# Load dataset
data_path = os.path.join("data", "Crop_recommendation.csv")
df = pd.read_csv(data_path)

# Features and labels
X = df.drop("label", axis=1)
y = df["label"]

# Encode labels
label_encoder = LabelEncoder()
y_encoded = label_encoder.fit_transform(y)

# Scale features
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(X_scaled, y_encoded, test_size=0.2, random_state=42)

# Train model with progress bar
n_estimators = 200
print(f"Training RandomForest with {n_estimators} trees...")

# Instead of fitting all at once, fit incrementally
model = RandomForestClassifier(n_estimators=1, warm_start=True, random_state=42)

for i in tqdm(range(1, n_estimators + 1), desc="Training Progress"):
    model.n_estimators = i
    model.fit(X_train, y_train)

# Evaluate
y_pred = model.predict(X_test)
print("\n✅ Training complete")
print("📊 Accuracy:", accuracy_score(y_test, y_pred))

# Save artifacts
os.makedirs("models", exist_ok=True)
joblib.dump(model, "models/rf_model.joblib")
joblib.dump(scaler, "models/scaler.joblib")
joblib.dump(label_encoder, "models/label_encoder.joblib")
print("💾 Model, scaler, and label encoder saved to 'models/'")

import pandas as pd
import os
import joblib

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report

# Dataset path
BASE_DIR = os.path.dirname(__file__)
DATASET_FILE = os.path.join(BASE_DIR, "dataset", "single_hand_data.csv")
MODEL_FILE = os.path.join(BASE_DIR, "sign_model.pkl")

# Load dataset
data = pd.read_csv(DATASET_FILE)

print("Dataset loaded successfully!")
print("Total samples:", len(data))
print("Total features:", len(data.columns) - 1)

# Separate features and labels
X = data.drop("label", axis=1)
y = data["label"]

print("\nSamples per sign:")
print(y.value_counts().sort_index())

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("\nTraining samples:", len(X_train))
print("Testing samples:", len(X_test))

# Create Random Forest model
print("\nTraining Random Forest Model...")

model = RandomForestClassifier(
    n_estimators=300,
    random_state=42,
)

# Train model
model.fit(X_train, y_train)

print("Training completed!")

# Predict test data
y_pred = model.predict(X_test)

# Calculate accuracy
accuracy = accuracy_score(y_test, y_pred)

print("\nModel Accuracy:", round(accuracy * 100, 2), "%")

# Classification report
print("\nClassification Report:")
print(classification_report(y_test, y_pred))

# Save trained model
joblib.dump(model, MODEL_FILE)

print("\nModel saved successfully!")
print("Model location:", MODEL_FILE)
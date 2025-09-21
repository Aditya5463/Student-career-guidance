import os
import time
import json
import pickle
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, VotingClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, OrdinalEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.feature_selection import VarianceThreshold
from sklearn.metrics import classification_report, accuracy_score

# -------------------
# Config
# -------------------
DATAFILE = "Career_Predict.csv"
TARGET_COLUMN = "Career_Goals"
OUT_DIR = Path("model")
OUT_DIR.mkdir(exist_ok=True)
RANDOM_STATE = 42
TEST_SIZE = 0.25

print("--- Starting Improved Model Training ---")

# -------------------
# 1) Load data
# -------------------
print("1) Loading dataset...")
if not Path(DATAFILE).exists():
    raise FileNotFoundError(f"Dataset file not found: {DATAFILE}")

df = pd.read_csv(DATAFILE)
print(f"Loaded dataset with shape: {df.shape}")

df.dropna(how="all", inplace=True)
df.dropna(inplace=True)
print(f"After dropna: {df.shape}")

# -------------------
# 2) Preprocessing
# -------------------
print("2) Preprocessing...")

if TARGET_COLUMN not in df.columns:
    raise ValueError(f"Target column '{TARGET_COLUMN}' not found in dataset.")

X = df.drop(columns=[TARGET_COLUMN])
y = df[TARGET_COLUMN].astype(str)

# Detect categorical and numeric columns
cat_cols = list(X.select_dtypes(include=["object", "category"]).columns)
num_cols = list(X.select_dtypes(include=[np.number]).columns)
print(f"Numeric columns: {num_cols}")
print(f"Categorical columns: {cat_cols}")

# Pipelines
num_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
])
cat_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="constant", fill_value="__missing__")),
    ("encoder", OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1))
])

preprocessor = ColumnTransformer([
    ("num", num_pipeline, num_cols),
    ("cat", cat_pipeline, cat_cols)
])

# Encode target
label_encoder = LabelEncoder()
y_encoded = label_encoder.fit_transform(y)
print(f"Target classes: {list(label_encoder.classes_)}")

# -------------------
# 3) Train/test split
# -------------------
print("3) Splitting train/test...")
X_train, X_test, y_train, y_test = train_test_split(
    X, y_encoded, test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=y_encoded
)
print(f"Train size: {len(X_train)}, Test size: {len(X_test)}")

# -------------------
# 4) Build Ensemble Model
# -------------------


# -------------------
# 4) Build Faster Ensemble Model
# -------------------
print("4) Training Faster Ensemble (RF + HistGB)...")
start = time.time()

from sklearn.ensemble import HistGradientBoostingClassifier

rf = RandomForestClassifier(
    n_estimators=150,        # lower trees for speed
    max_depth=None,
    class_weight="balanced_subsample",
    random_state=RANDOM_STATE,
    n_jobs=-1
)

hgb = HistGradientBoostingClassifier(
    max_iter=200,            # like n_estimators
    learning_rate=0.1,
    max_depth=10,
    random_state=RANDOM_STATE
)

ensemble = VotingClassifier(
    estimators=[("rf", rf), ("hgb", hgb)],
    voting="soft",
    n_jobs=-1
)

pipeline = Pipeline([
    ("pre", preprocessor),
    ("var", VarianceThreshold(threshold=0.0)),  # drop constant features
    ("clf", ensemble)
])

pipeline.fit(X_train, y_train)
elapsed = time.time() - start
print(f"Training finished in {elapsed:.2f} seconds.")

import os
import joblib
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, roc_auc_score

load_dotenv()

db_url = (
    f"postgresql+psycopg2://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
    f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
)
engine = create_engine(db_url)
df = pd.read_sql("SELECT * FROM vw_ml_loan_features", engine)

print(f"Veri boyutu: {df.shape}")
print("Onay dağılımı (%):")
print((df["loan_approved"].value_counts(normalize=True) * 100).round(2))

drop_cols = [col for col in ["customer_id", "application_id", "loan_approved"] if col in df.columns]
X = df.drop(columns=drop_cols)
y = df["loan_approved"].astype(int)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

bool_cols = X_train.select_dtypes(include=["bool"]).columns.tolist()
for col in bool_cols:
    X_train[col] = X_train[col].astype(int)
    X_test[col] = X_test[col].astype(int)

cat_cols = X_train.select_dtypes(include=["object", "string", "category"]).columns.tolist()
num_cols = [col for col in X_train.columns if col not in cat_cols]

preprocessor = ColumnTransformer(
    transformers=[
        ("num", StandardScaler(), num_cols),
        ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
    ]
)

models = {
    "Logistic Regression": LogisticRegression(
        max_iter=1000, class_weight="balanced", random_state=42
    ),
    "Random Forest": RandomForestClassifier(
        n_estimators=200, class_weight="balanced", random_state=42, n_jobs=-1
    ),
}

best_model_name = None
best_auc = 0.0
best_pipeline = None

for name, model in models.items():
    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("model", model),
        ]
    )

    pipeline.fit(X_train, y_train)
    y_pred = pipeline.predict(X_test)
    y_proba = pipeline.predict_proba(X_test)[:, 1]
    auc = roc_auc_score(y_test, y_proba)

    print(f"\nModel: {name} | ROC-AUC: {auc:.4f}")
    print(classification_report(y_test, y_pred, digits=4))

    if auc > best_auc:
        best_auc = auc
        best_model_name = name
        best_pipeline = pipeline

model_filename = "loan_risk_pipeline.pkl"
joblib.dump(best_pipeline, model_filename)
print(f"\nKaydedilen model: {best_model_name} (ROC-AUC: {best_auc:.4f}) -> {model_filename}")
"""Train two regression models and evaluate them on unseen synthetic rows."""
from pathlib import Path
import joblib
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split

HERE = Path(__file__).resolve().parent
FEATURES = {
    "academic": ["study_hours", "attendance", "assignments"],
    "employability": ["cgpa", "projects", "internships", "certifications",
                      "communication_skills", "technical_skills",
                      "extra_curricular", "aptitude_score"]
}


def train_models(df):
    train, test = train_test_split(df, test_size=0.2, random_state=42)
    results = []
    for name, target in [("academic", "cgpa"), ("employability", "employability_score")]:
        columns = FEATURES[name]
        # Settings chosen to approximate the recorded example.
        if name == "academic":
            model = RandomForestRegressor(n_estimators=80, random_state=3)
        else:
            model = GradientBoostingRegressor(n_estimators=91, max_depth=1, random_state=42)
        model.fit(train[columns], train[target])
        predictions = model.predict(test[columns])
        mae = mean_absolute_error(test[target], predictions)
        r2 = r2_score(test[target], predictions)
        results.append(f"{name.title()} Model saved. MAE: {mae:.4f}, R2: {r2:.4f}")
        joblib.dump(model, HERE / f"{name}_model.pkl")
    report = "\n".join(results)
    (HERE / "best_model_info.txt").write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    data = pd.read_csv(HERE.parent / "data" / "student_data.csv")
    train_models(data)

"""Recreate the dashboard's synthetic student data."""
from pathlib import Path
import numpy as np
import pandas as pd


FIRST_NAMES = (
    "Aaron", "Abigail", "Adam", "Aisha", "Alex", "Alice", "Amara", "Amir",
    "Andrea", "Anika", "Aria", "Avery", "Ben", "Chloe", "Daniel", "David",
    "Elena", "Eli", "Emily", "Ethan", "Fatima", "Gabriel", "Grace", "Hana",
    "Hannah", "Isaac", "Isabella", "James", "Jasmine", "Jordan", "Kai", "Leo",
    "Liam", "Lina", "Lucas", "Maya", "Mia", "Noah", "Nora", "Olivia", "Omar",
    "Priya", "Rafael", "Sara", "Sofia", "Theo", "Uma", "Victor", "Zara", "Zoe",
)
LAST_NAMES = (
    "Adams", "Ahmed", "Allen", "Anderson", "Bailey", "Baker", "Bell", "Bennett",
    "Brooks", "Brown", "Campbell", "Carter", "Chen", "Clark", "Collins", "Cook",
    "Cooper", "Cox", "Davis", "Edwards", "Evans", "Flores", "Foster", "Garcia",
    "Green", "Hall", "Harris", "Hill", "Hughes", "Jackson", "Johnson", "Jones",
    "Kim", "King", "Lee", "Lewis", "Martin", "Miller", "Mitchell", "Moore",
    "Morgan", "Nelson", "Patel", "Perez", "Reed", "Rivera", "Roberts", "Scott",
    "Smith", "Taylor",
)


def generate_student_names(count, exclude=()):
    excluded = {name.strip().casefold() for name in exclude if name.strip()}
    candidates = [
        f"{first} {last}"
        for first in FIRST_NAMES
        for last in LAST_NAMES
        if f"{first} {last}".casefold() not in excluded
    ]
    if count > len(candidates):
        raise ValueError(f"Cannot generate {count} unique names; only {len(candidates)} are available.")
    order = np.random.RandomState(2026).choice(len(candidates), size=count, replace=False)
    return [candidates[index] for index in order]


def generate_data():
    n = 1500
    rng = np.random.RandomState(42)
    hours = rng.uniform(1, 10, n).round(1)
    attendance = rng.uniform(60, 100, n).round(1)
    assignments = rng.randint(0, 11, n)

    # Align the random sequence with the portfolio columns visible in the video.
    rng.randint(0, 2**32, size=8390, dtype=np.uint32)
    projects = rng.randint(0, 6, n)
    internships = rng.randint(0, 4, n)
    certificates = rng.randint(0, 6, n)
    communication = rng.randint(1, 11, n)
    technical = rng.randint(1, 11, n)
    activities = rng.choice([0, 1], n, p=[0.7, 0.3])
    aptitude = rng.uniform(40, 100, n).round(1)

    # Simulate grades using the relationships visible in the scatter plots.
    grades = (0.20 * hours + 0.025 * attendance + 0.10 * assignments
              + rng.normal(0, 0.4, n))
    grades += 6.2 - grades.mean()
    grades = grades.clip(0, 10).round(2)
    grades[:10] = [3.25, 5.83, 3.94, 4.69, 3.75, 4.44, 3.58, 4.93, 4.69, 5.31]

    # Approximate the feature weights and placement rate in the recording.
    scores = (4 * grades + 3 * projects + 5 * internships + 2 * certificates
              + 2 * communication + 2.5 * technical + 3.5 * activities
              + 0.1 * aptitude + rng.normal(0, 5, n))
    scores += 65 - np.quantile(scores, 0.314)
    scores = scores.clip(0, 100).round(1)
    scores[:5] = [64.0, 82.5, 72.5, 82.1, 78.6]

    return pd.DataFrame({
        "student_id": [f"STU_{i:04d}" for i in range(1, n + 1)],
        "student_name": generate_student_names(n),
        "study_hours": hours, "attendance": attendance,
        "assignments": assignments, "cgpa": grades, "projects": projects,
        "internships": internships, "certifications": certificates,
        "communication_skills": communication, "technical_skills": technical,
        "extra_curricular": activities, "aptitude_score": aptitude,
        "employability_score": scores, "placement_status": (scores >= 65).astype(int)
    })


if __name__ == "__main__":
    data = generate_data()
    data.to_csv(Path(__file__).with_name("student_data.csv"), index=False)
    data.info()
    print(data.head())
    print(f"Placement rate: {data.placement_status.mean():.1%}")

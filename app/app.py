"""Launch from the student folder with python -m streamlit run app/app.py."""
from pathlib import Path
import sys
import joblib
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from data.generate_data import generate_data
from model.train_model import train_models

st.set_page_config(page_title="Employability & Academic Analytics", page_icon="🎓",
                   layout="wide", initial_sidebar_state="expanded")
st.markdown("""
<style>
.prediction-card {
    background: white;
    color: #31333f;
    border-radius: 14px;
    padding: 22px;
    box-shadow: 0 4px 8px rgba(0,0,0,0.10);
    margin-bottom: 10px;
}
.prediction-card h3 {padding: 10px 0 24px;}
.prediction-card strong {display:block; font-size:2.5rem; padding-bottom:12px;}
[data-testid="stMetric"] {
    padding: 12px 16px;
    border-radius: 10px;
    box-shadow: 0 2px 6px rgba(0,0,0,0.07);
}
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def load_project():
    path = ROOT / "data" / "student_data.csv"
    if not path.exists():
        generate_data().to_csv(path, index=False)
    df = pd.read_csv(path)
    paths = [ROOT / "model" / f"{key}_model.pkl" for key in ("academic", "employability")]
    if any(not p.exists() or p.stat().st_mtime < max(path.stat().st_mtime, (ROOT / "model" / "train_model.py").stat().st_mtime) for p in paths):
        train_models(df)
    return df, joblib.load(paths[0]), joblib.load(paths[1])


df, academic_model, career_model = load_project()
st.title("🎓 Employability Prediction & Academic Performance Analytics")
st.divider()

# Shared inputs for the prediction page
with st.sidebar:
    st.subheader("📝 Input Parameters")
    with st.expander("📚 Academic Habits", expanded=True):
        hours = st.slider("Study Hours/Day", 1.0, 10.0, 6.5, 0.1)
        attendance = st.slider("Attendance %", 50.0, 100.0, 85.0, 1.0)
        assignments = st.slider("Assignments Completed", 0, 10, 8)
    with st.expander("💻 Professional Skills", expanded=True):
        technical = st.slider("Technical Skills (1-10)", 1, 10, 7)
        communication = st.slider("Communication Skills (1-10)", 1, 10, 7)
        aptitude = st.slider("Aptitude Score (0-100)", 0, 100, 75)
    with st.expander("🛠️ Portfolio & Others", expanded=True):
        projects = st.number_input("Major Projects", 0, 10, 2)
        internships = st.number_input("Internships", 0, 5, 1)
        certificates = st.number_input("Certifications", 0, 10, 3)
        activities = st.checkbox("Extra-curricular Activities")
    st.divider()
    st.caption("Synthetic student data for practice. Scores are for demonstration only.")

explorer, academics, jobs, prediction, eligible = st.tabs([
    "📊 Dataset Explorer", "📈 Academic Analytics",
    "💼 Employability Analysis", "🎯 Predictive Engine",
    "✅ Eligible Students"
])


@st.cache_data
def chart(kind):
    # Cache the rendered charts so sliders respond quickly.
    from io import BytesIO
    fig, ax = plt.subplots(figsize=(12, 8) if kind == "heatmap" else (6, 4.5))
    if kind == "heatmap":
        sns.heatmap(df.corr(numeric_only=True), annot=True, fmt=".2f",
                    cmap="Blues", ax=ax)
    elif kind in ("study_hours", "attendance"):
        sns.regplot(data=df, x=kind, y="cgpa", scatter_kws={"alpha": 0.2},
                    color="green" if kind == "attendance" else "#1f77b4",
                    seed=42, ax=ax)
    elif kind == "placement":
        sns.scatterplot(data=df, x="cgpa", y="employability_score",
                        hue="placement_status", palette=["#22699b", "#10b981"], ax=ax)
    else:
        sns.boxplot(data=df, x="technical_skills", y="employability_score",
                    color="#1f77b4", ax=ax)
    buffer = BytesIO()
    fig.savefig(buffer, format="png", dpi=140, bbox_inches="tight")
    plt.close(fig)
    return buffer.getvalue()


def next_student_id(data):
    existing_ids = set(data["student_id"].astype(str))
    number = 1
    while f"STU_{number:04d}" in existing_ids:
        number += 1
    return f"STU_{number:04d}"


# Page 1
with explorer:
    st.header("Student Data Overview")
    st.dataframe(df, height=400, width="stretch")
    if st.session_state.pop("student_added", False):
        st.success("Student added. The dataset, charts, and prediction models have been refreshed.")
    if st.session_state.pop("student_updated", False):
        st.success("Student updated. The dataset, charts, and prediction models have been refreshed.")
    with st.expander("Edit a student"):
        selected_id = st.selectbox("Student ID to edit", df["student_id"].tolist())
        selected_student = df.loc[df["student_id"] == selected_id].copy()
        if "student_name" not in selected_student.columns:
            selected_student.insert(1, "student_name", "")
        with st.form("edit_student_form"):
            edited_student = st.data_editor(
                selected_student,
                hide_index=True,
                width="stretch",
                key=f"edit_student_{selected_id}",
                column_config={
                    "student_id": st.column_config.TextColumn("Student ID", disabled=True),
                    "placement_status": st.column_config.NumberColumn(
                        "Placement Status", disabled=True
                    ),
                },
            )
            save_student = st.form_submit_button("Save student changes", type="primary")
        if save_student:
            required_data = edited_student.drop(columns=["student_name"], errors="ignore")
            if required_data.isna().any().any():
                st.error("Student data fields cannot be empty.")
            else:
                updated_df = df.copy()
                if "student_name" not in updated_df.columns:
                    updated_df.insert(1, "student_name", "")
                row_index = updated_df.index[updated_df["student_id"] == selected_id][0]
                edited_row = edited_student.iloc[0].copy()
                edited_row["student_name"] = (
                    edited_student["student_name"].fillna("").astype(str).str.strip().iloc[0]
                )
                edited_row["placement_status"] = int(edited_row["employability_score"] >= 65)
                for column, value in edited_row.items():
                    updated_df.at[row_index, column] = value
                updated_df.to_csv(ROOT / "data" / "student_data.csv", index=False)
                st.session_state["student_updated"] = True
                load_project.clear()
                chart.clear()
                st.rerun()
    with st.expander("Add a student"):
        st.caption(f"New student ID: {next_student_id(df)}. Existing records are not editable.")
        with st.form("add_student_form"):
            student_name = st.text_input("Student Name")
            st.subheader("Academic Habits")
            habit_cols = st.columns(3)
            hours = habit_cols[0].number_input("Study Hours/Day", 1.0, 10.0, 6.5, 0.1)
            attendance = habit_cols[1].number_input("Attendance %", 50.0, 100.0, 85.0, 1.0)
            assignments = habit_cols[2].number_input("Assignments Completed", 0, 10, 8)
            st.subheader("Academic and Professional Data")
            skill_cols = st.columns(3)
            cgpa = skill_cols[0].number_input("CGPA", 0.0, 10.0, 6.0, 0.01)
            technical = skill_cols[1].number_input("Technical Skills (1-10)", 1, 10, 7)
            communication = skill_cols[2].number_input("Communication Skills (1-10)", 1, 10, 7)
            aptitude = skill_cols[0].number_input("Aptitude Score", 0.0, 100.0, 75.0, 1.0)
            st.subheader("Portfolio and Employability")
            portfolio_cols = st.columns(3)
            projects = portfolio_cols[0].number_input("Major Projects", 0, 10, 2)
            internships = portfolio_cols[1].number_input("Internships", 0, 5, 1)
            certificates = portfolio_cols[2].number_input("Certifications", 0, 10, 3)
            activities = st.checkbox("Extra-curricular Activities")
            employability_score = st.number_input("Employability Score", 0.0, 100.0, 65.0, 0.1)
            add_student = st.form_submit_button("Add student", type="primary")
        if add_student:
            if not student_name.strip():
                st.error("Enter a student name before adding the record.")
            else:
                student = {
                    "student_id": next_student_id(df),
                    "student_name": student_name.strip(),
                    "study_hours": hours,
                    "attendance": attendance,
                    "assignments": assignments,
                    "cgpa": cgpa,
                    "projects": projects,
                    "internships": internships,
                    "certifications": certificates,
                    "communication_skills": communication,
                    "technical_skills": technical,
                    "extra_curricular": int(activities),
                    "aptitude_score": aptitude,
                    "employability_score": employability_score,
                    "placement_status": int(employability_score >= 65),
                }
                updated_df = df.copy()
                if "student_name" not in updated_df.columns:
                    updated_df.insert(1, "student_name", "")
                updated_df = pd.concat([updated_df, pd.DataFrame([student])], ignore_index=True)
                updated_df.to_csv(ROOT / "data" / "student_data.csv", index=False)
                st.session_state["student_added"] = True
                load_project.clear()
                chart.clear()
                st.rerun()
    left, middle, right = st.columns(3)
    left.metric("Total Records", len(df))
    middle.metric("Avg CGPA", f"{df.cgpa.mean() * 10:.1f}%")
    right.metric("Placement Rate", f"{df.placement_status.mean():.1%}")
    st.header("Feature Correlation")
    st.image(chart("heatmap"), width="stretch")

# Page 2
with academics:
    st.header("Academic Performance Trends")
    left, right = st.columns(2)
    left.write("Study Hours vs CGPA")
    left.image(chart("study_hours"), width="stretch")
    right.write("Attendance vs CGPA")
    right.image(chart("attendance"), width="stretch")

# Page 3
with jobs:
    st.header("Employability Distribution")
    left, right = st.columns(2)
    left.write("CGPA vs Employability Score")
    left.image(chart("placement"), width="stretch")
    right.write("Technical Skills vs Employability Score")
    right.image(chart("technical"), width="stretch")

# Eligible students
with eligible:
    st.header("Eligible Students")
    st.caption(
        "Students must meet every minimum: 6 study hours/day, 75% attendance, "
        "7 assignments, technical and communication skills of 7/10, and 70 aptitude."
    )
    eligible_columns = ["student_id"]
    if "student_name" in df.columns:
        eligible_columns.append("student_name")
    eligible_columns.extend([
        "study_hours",
        "attendance",
        "assignments",
        "technical_skills",
        "communication_skills",
        "aptitude_score",
    ])
    eligible_students = df.loc[
        (df["study_hours"] >= 6)
        & (df["attendance"] >= 75)
        & (df["assignments"] >= 7)
        & (df["technical_skills"] >= 7)
        & (df["communication_skills"] >= 7)
        & (df["aptitude_score"] >= 70),
        eligible_columns,
    ].sort_values("student_id")
    st.metric("Eligible Students", len(eligible_students))
    if eligible_students.empty:
        st.info("No students currently meet all of these criteria.")
    else:
        st.dataframe(eligible_students, hide_index=True, width="stretch")


def card(column, title, value, detail, color):
    column.markdown(f"""
    <div class="prediction-card" style="border-left:5px solid {color}">
        <h3>{title}</h3>
        <strong style="color:{color}">{value}</strong>
        <p>{detail}</p>
    </div>
    """, unsafe_allow_html=True)


# Page 4
with prediction:
    st.header("Integrated Prediction Engine")
    if st.button("🚀 GENERATE CAREER REPORT", width="stretch"):
        habits = pd.DataFrame([{"study_hours": hours, "attendance": attendance,
                                "assignments": assignments}])
        cgpa = round(float(academic_model.predict(habits)[0]), 2)
        profile = pd.DataFrame([{
            "cgpa": cgpa, "projects": projects, "internships": internships,
            "certifications": certificates, "communication_skills": communication,
            "technical_skills": technical, "extra_curricular": int(activities),
            "aptitude_score": aptitude
        }])
        score = round(float(career_model.predict(profile).clip(0, 100)[0]), 1)
        status = "LIKELY PLACED" if score >= 65 else "NEEDS IMPROVEMENT"
        left, right = st.columns(2)
        card(left, "Academic Forecast", f"{cgpa:.2f} CGPA",
             "Based on your current study habits and attendance.", "#2563eb")
        card(right, "Employability Score", f"{score:.1f}%",
             f"Status: <b>{status}</b>", "#10b981" if score >= 65 else "#e67e22")
        st.header("💡 Personalized Recommendations")
        if score >= 85:
            st.success("You have a strong profile! Maintain your CGPA and keep participating in extra-curricular activities to stay competitive.")
        else:
            tips = []
            if attendance < 75 or assignments < 7 or hours < 4:
                tips.append("Attend classes regularly and schedule time to finish assignments.")
            if technical < 8 or projects < 3:
                tips.append("Build a project that demonstrates your technical skills.")
            if internships < 2:
                tips.append("Apply for internships related to your target role.")
            if communication < 8:
                tips.append("Practice explaining your projects in mock interviews.")
            if aptitude < 75:
                tips.append("Practice timed aptitude questions and review your mistakes.")
            for tip in tips or ["Review your portfolio with a mentor before applying."]:
                st.info(tip)
        st.caption("The percentage is a simulated score out of 100. It does not measure the probability of getting a job.")

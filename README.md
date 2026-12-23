# Employability Prediction & Academic Performance Analytics

## Run in Antigravity on Windows

1. Extract the ZIP and open the **student** folder using **File → Open Folder**. Check that requirements.txt appears directly in the Explorer.
2. Install Python 3.12 if needed. Choose **Terminal → New Terminal** and run these commands in PowerShell, one line at a time.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe data/generate_data.py
.\.venv\Scripts\python.exe model/train_model.py
.\.venv\Scripts\python.exe -m streamlit run app/app.py
```

3. Open the Local URL printed in the terminal, usually http://localhost:8501. Press Ctrl+C to stop. To reopen later, run just the last line. If Windows cannot find py, use python in the first command with Python 3.12 installed.

The ZIP includes the generated CSV. The data command recreates it. Training creates academic_model.pkl, employability_model.pkl and best_model_info.txt inside model. The app also creates missing data and models automatically. Use locally trained model files. After changing the data or training code, stop Streamlit, train again and relaunch.

## Check each page

1. **Dataset Explorer** shows 1,500 rows, average CGPA above 60% (CGPA is generated on a 0–10 scale and shown as a percentage), placement rate 68.7% and a correlation heatmap.
2. **Academic Analytics** plots study hours and attendance against CGPA.
3. **Employability Analysis** shows scores by CGPA, placement status and technical skill level.
4. **Predictive Engine** uses the sidebar values. Click **GENERATE CAREER REPORT** after each change.
5. **Eligible Students** lists student IDs that meet all these minimum criteria: 6 study hours/day, 75% attendance, 7 assignments, technical and communication skills of 7/10, and 70 aptitude. The first three tabs describe the full dataset.

In **Dataset Explorer**, the data table remains read-only. Use **Edit a student** to select and update one existing record, or **Add a student** to append a new one. Student IDs are assigned automatically for new records, and placement status follows the 65-point employability threshold. Saving either form updates `data/student_data.csv` and refreshes charts and prediction models. Running `data/generate_data.py` recreates the synthetic dataset and removes added students and edits.

| Input from the video | Value |
|---|---|
| Study Hours/Day | 10 |
| Attendance % | 60 |
| Assignments Completed | 5 |
| Technical Skills | 10 |
| Communication Skills | 10 |
| Aptitude Score | 100 |
| Major Projects | 10 |
| Internships | 3 |
| Certifications | 10 |
| Extra-curricular Activities | Checked |

The tested example gives **4.91 CGPA**, **97.3%** and **LIKELY PLACED**.

## How the reconstruction works

The recording only shows parts of the source. This version reproduces the five tabs and visible workflow. The data generator uses seeded synthetic inputs, generates unique illustrative student names, copies visible sample grades and scores, and approximates the remaining values. Names are fictional and do not identify real students. Model settings were selected to reproduce the recorded example. Other results, plots, metrics and spacing may differ. No external dataset is needed.

A random forest estimates CGPA. A gradient boosting regressor uses that estimate and the skill and portfolio inputs to estimate a score out of 100. A score of 65 or higher triggers the positive status. The score is not a hiring probability. Some controls extend beyond the training data, including projects above 5. Use this as a coding demonstration only.

from flask import Flask, render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
from PyPDF2 import PdfReader
import os, re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
ALLOWED_EXTENSIONS = {"pdf"}

app = Flask(__name__)
app.secret_key = "smart-resume-analyzer-2026"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

SKILLS = [
    "python", "java", "c++", "c", "html", "css", "javascript", "typescript",
    "react", "node.js", "nodejs", "flask", "django", "mongodb", "mysql", "sql",
    "postgresql", "git", "github", "machine learning", "data science",
    "artificial intelligence", "cloud computing", "aws", "azure", "docker",
    "kubernetes", "android", "iot", "rest api", "api", "bootstrap", "tailwind",
    "figma", "firebase", "excel", "power bi", "tableau"
]

DISPLAY_NAMES = {"c++":"C++","c":"C","python":"Python","java":"Java","html":"HTML",
"css":"CSS","javascript":"JavaScript","typescript":"TypeScript","react":"React",
"node.js":"Node.js","nodejs":"Node.js","flask":"Flask","django":"Django",
"mongodb":"MongoDB","mysql":"MySQL","sql":"SQL","postgresql":"PostgreSQL",
"git":"Git","github":"GitHub","machine learning":"Machine Learning",
"data science":"Data Science","artificial intelligence":"Artificial Intelligence",
"cloud computing":"Cloud Computing","aws":"AWS","azure":"Azure","docker":"Docker",
"kubernetes":"Kubernetes","android":"Android","iot":"IoT","rest api":"REST API",
"api":"API","bootstrap":"Bootstrap","tailwind":"Tailwind","figma":"Figma",
"firebase":"Firebase","excel":"Excel","power bi":"Power BI","tableau":"Tableau"}

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_resume_text(pdf_path):
    reader = PdfReader(pdf_path)
    pages = []
    for page in reader.pages:
        try:
            text = page.extract_text() or ""
        except Exception:
            text = ""
        if text.strip():
            pages.append(text.strip())
    return "\n".join(pages)

def contains_skill(text, skill):
    # Avoid treating "c" as a match in every word.
    if skill == "c":
        return bool(re.search(r"(?<![a-z])c(?![a-z])", text.lower()))
    if skill == "c++":
        return "c++" in text.lower()
    return re.search(r"(?<![a-z0-9])" + re.escape(skill.lower()) + r"(?![a-z0-9])", text.lower()) is not None

def extract_skills(text):
    return [s for s in SKILLS if contains_skill(text, s)]

def calculate_match(resume_skills, job_skills):
    if not job_skills:
        return 0
    matched = set(resume_skills) & set(job_skills)
    return round((len(matched) / len(set(job_skills))) * 100)

def make_suggestions(missing, score):
    suggestions = []
    if not missing:
        suggestions.append("Excellent! Your resume covers all detected job skills.")
    else:
        suggestions.append("Consider adding these relevant skills if you genuinely have experience with them.")
        if len(missing) > 0:
            suggestions.append("Add measurable project or internship examples for the missing skills you know.")
    if score < 50:
        suggestions.append("Tailor your professional summary and project descriptions to the target job.")
    elif score < 80:
        suggestions.append("Strengthen the resume with keywords and quantified achievements from the job description.")
    else:
        suggestions.append("Your keyword match is strong. Keep the resume concise and ATS-friendly.")
    suggestions.append("Use clear headings such as Skills, Projects, Education and Certifications.")
    return suggestions

@app.errorhandler(413)
def too_large(_):
    flash("File is too large. Please upload a PDF under 5 MB.", "error")
    return redirect(url_for("home"))

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/analyze", methods=["POST"])
def analyze():
    resume = request.files.get("resume")
    job_description = request.form.get("job_description", "").strip()

    if not resume or not resume.filename:
        flash("Please select a PDF resume.", "error")
        return redirect(url_for("home"))
    if not allowed_file(resume.filename):
        flash("Only PDF files are allowed.", "error")
        return redirect(url_for("home"))
    if not job_description:
        flash("Please paste a job description.", "error")
        return redirect(url_for("home"))

    filename = secure_filename(resume.filename)
    if not filename:
        flash("Invalid file name.", "error")
        return redirect(url_for("home"))

    file_path = os.path.join(UPLOAD_FOLDER, filename)
    resume.save(file_path)

    try:
        resume_text = extract_resume_text(file_path)
    except Exception:
        flash("Could not read this PDF. Try a normal text-based PDF.", "error")
        return redirect(url_for("home"))

    if not resume_text.strip():
        flash("No selectable text was found in this PDF. Scanned/image PDFs need OCR.", "error")
        return redirect(url_for("home"))

    resume_skills = extract_skills(resume_text)
    job_skills = extract_skills(job_description)
    matched_skills = sorted(set(resume_skills) & set(job_skills))
    missing_skills = sorted(set(job_skills) - set(resume_skills))
    score = calculate_match(resume_skills, job_skills)

    return render_template(
        "result.html", score=score,
        resume_skills=resume_skills, job_skills=job_skills,
        matched_skills=matched_skills, missing_skills=missing_skills,
        suggestions=make_suggestions(missing_skills, score),
        filename=filename
    )

@app.route("/updates")
def updates():
    return render_template("updates.html")

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)

import pdfplumber
import docx


SKILLS_DB = [

    "python",
    "django",
    "flask",
    "sql",
    "mysql",
    "postgresql",
    "javascript",
    "html",
    "css",
    "bootstrap",
    "react",
    "nodejs",
    "java",
    "c",
    "c++",
    "power bi",
    "tableau",
    "machine learning",
    "data analysis",
    "pandas",
    "numpy",
    "excel",
    "git",
    "github",
    "linux",
    "api",
    "rest api",
    "mongodb",
    "firebase",

]


def extract_text_from_pdf(pdf_path):

    text = ""

    try:

        with pdfplumber.open(pdf_path) as pdf:

            for page in pdf.pages:

                extracted = page.extract_text()

                if extracted:
                    text += extracted + "\n"

    except Exception as e:

        print("PDF Error:", e)

    return text


def extract_text_from_docx(docx_path):

    text = ""

    try:

        document = docx.Document(docx_path)

        for para in document.paragraphs:

            text += para.text + "\n"

    except Exception as e:

        print("DOCX Error:", e)

    return text


def clean_resume_text(text):

    text = text.lower()

    text = text.replace('\n', ' ')

    text = text.replace('\t', ' ')

    text = " ".join(text.split())

    return text


def extract_resume_text(file_path):

    if file_path.endswith('.pdf'):

        text = extract_text_from_pdf(file_path)

    elif file_path.endswith('.docx'):

        text = extract_text_from_docx(file_path)

    else:

        text = ""

    cleaned_text = clean_resume_text(text)

    return cleaned_text


def extract_skills(resume_text):

    detected_skills = []

    for skill in SKILLS_DB:

        if skill.lower() in resume_text:

            detected_skills.append(skill)

    return detected_skills


def calculate_ats_score(resume_text, detected_skills):

    score = 0

    suggestions = []

    # Skill Score

    skill_score = min(len(detected_skills) * 5, 50)

    score += skill_score

    # Resume Length

    word_count = len(resume_text.split())

    if word_count > 300:

        score += 20

    else:

        suggestions.append(
            "Increase resume content and project details."
        )

    # Projects Section

    if "project" in resume_text:

        score += 10

    else:

        suggestions.append(
            "Add project section."
        )

    # Education Section

    if "education" in resume_text:

        score += 10

    else:

        suggestions.append(
            "Add education details."
        )

    # Experience Section

    if "experience" in resume_text:

        score += 10

    else:

        suggestions.append(
            "Add experience section."
        )

    if score >= 80:

        suggestions.append(
            "Excellent ATS-ready resume."
        )

    elif score >= 60:

        suggestions.append(
            "Good resume but can be improved."
        )

    else:

        suggestions.append(
            "Resume needs significant improvement."
        )

    return score, suggestions

def calculate_job_match(resume_text, job_description):

    resume_text = resume_text.lower()
    job_description = job_description.lower()

    matched_skills = []
    missing_skills = []

    for skill in SKILLS_DB:

        if skill in job_description:

            if skill in resume_text:

                matched_skills.append(skill)

            else:

                missing_skills.append(skill)

    if len(matched_skills) + len(missing_skills) > 0:

        match_score = int(
            (
                len(matched_skills)
                /
                (
                    len(matched_skills)
                    + len(missing_skills)
                )
            ) * 100
        )

    else:

        match_score = 0

    return match_score, missing_skills
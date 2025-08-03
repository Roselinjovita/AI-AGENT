import streamlit as st
import fitz  # PyMuPDF
import spacy
import pandas as pd
import difflib

# Load Spacy NLP model
nlp = spacy.load("en_core_web_sm")

# Sample job dataset (replace with scraped data or API later)
JOB_DATA = pd.DataFrame([
    {"title": "Data Analyst", "skills": ["SQL", "Python", "Excel", "Data Visualization"]},
    {"title": "Machine Learning Engineer", "skills": ["Python", "TensorFlow", "Scikit-learn", "Deep Learning"]},
    {"title": "Business Analyst", "skills": ["Excel", "Power BI", "Communication", "SQL"]},
    {"title": "Software Developer", "skills": ["Java", "Spring Boot", "Git", "OOP"]},
])

def extract_text_from_pdf(uploaded_file):
    doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
    text = ""
    for page in doc:
        text += page.get_text()
    return text

def extract_skills(resume_text):
    doc = nlp(resume_text)
    keywords = []
    for token in doc:
        if token.pos_ in ["NOUN", "PROPN", "VERB"] and len(token.text) > 2:
            keywords.append(token.lemma_.lower())
    return list(set(keywords))

def match_jobs(user_skills):
    matched_jobs = []
    for _, job in JOB_DATA.iterrows():
        overlap = set(user_skills).intersection(set(s.lower() for s in job["skills"]))
        score = len(overlap) / len(job["skills"])
        matched_jobs.append({"title": job["title"], "match_score": round(score * 100, 2), "skills_matched": list(overlap)})
    matched_jobs = sorted(matched_jobs, key=lambda x: x["match_score"], reverse=True)
    return matched_jobs

# Streamlit UI
st.set_page_config(page_title="JobFit AI", layout="centered")
st.title("🤖 JobFit Agent – Resume & Job Matching AI")

uploaded_file = st.file_uploader("Upload your Resume (PDF only)", type=["pdf"])

if uploaded_file:
    resume_text = extract_text_from_pdf(uploaded_file)
    st.subheader("📄 Resume Preview")
    st.text_area("Extracted Resume Text", resume_text[:1000], height=200)

    user_skills = extract_skills(resume_text)
    st.subheader("🧠 Extracted Skills")
    st.write(user_skills)

    st.subheader("💼 Best Job Matches")
    matched_jobs = match_jobs(user_skills)
    for job in matched_jobs:
        st.markdown(f"**{job['title']}**")
        st.progress(job['match_score'] / 100)
        st.write(f"✅ Skills matched: {', '.join(job['skills_matched'])}")
        st.write("---")

    st.subheader("📌 Resume Suggestions")
    all_skills = set().union(*[set(j['skills']) for j in JOB_DATA.to_dict('records')])
    missing_skills = all_skills - set(user_skills)
    st.write("Consider adding these relevant skills to your resume if applicable:")
    st.write(sorted(missing_skills))
else:
    st.info("Please upload a resume to see job matches and suggestions.")

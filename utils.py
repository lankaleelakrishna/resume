import re
from PyPDF2 import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
import plotly
import plotly.graph_objects as go
import json

# --- Extract text from PDF ---
def extract_text_from_pdf(file_path):
    text = ""
    reader = PdfReader(file_path)
    for page in reader.pages:
        text += page.extract_text() or ""
    return text

# --- Calculate similarity score ---
def calculate_similarity(resume_text, jd_text):
    vectorizer = TfidfVectorizer()
    vectors = vectorizer.fit_transform([resume_text, jd_text])
    similarity = cosine_similarity(vectors[0:1], vectors[1:2])[0][0]
    return round(similarity * 100, 2)

# --- Skills extraction ---
SKILLS_DB = ["python","flask","django","sql","mysql","html","css","javascript",
             "pandas","numpy","machine learning","data analysis","api","git","docker"]

def extract_skills(text):
    text = text.lower()
    return list({skill for skill in SKILLS_DB if re.search(rf"\b{re.escape(skill)}\b", text)})

def compare_skills(resume_text, jd_text):
    resume_skills = extract_skills(resume_text)
    jd_skills = extract_skills(jd_text)
    matched = [s for s in jd_skills if s in resume_skills]
    missing = [s for s in jd_skills if s not in resume_skills]
    return matched, missing

# --- Generate Plotly chart JSON ---
def generate_plotly_chart(matched, missing):
    """
    Returns JSON for an interactive Plotly pie chart
    """
    labels = ['Matched', 'Missing']
    values = [len(matched), len(missing)]
    colors = ['green', 'red']

    fig = go.Figure(data=[go.Pie(labels=labels, values=values, marker_colors=colors, hole=0.4)])
    fig.update_layout(title='Skill Match Overview', margin=dict(t=50, b=0, l=0, r=0))

    return json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)

# --- Generate PDF report ---
def generate_pdf_report(file_path, score, matched, missing, chart_img_path=None):
    doc = SimpleDocTemplate(file_path)
    styles = getSampleStyleSheet()
    elements = []

    # Title
    elements.append(Paragraph("<b>AI-Powered Resume Analysis Report</b>", styles['Title']))
    elements.append(Spacer(1, 12))

    # Match Score
    elements.append(Paragraph(f"<b>Match Score:</b> {score}%", styles['Normal']))
    elements.append(Spacer(1, 12))

    # Matched Skills Table
    if matched:
        matched_data = [["Matched Skills"]] + [[skill] for skill in matched]
        table = Table(matched_data)
        table.setStyle(TableStyle([
            ('BACKGROUND',(0,0),(-1,0),colors.green),
            ('TEXTCOLOR',(0,0),(-1,0),colors.white),
            ('ALIGN',(0,0),(-1,-1),'CENTER'),
            ('BOX',(0,0),(-1,-1),1,colors.black)
        ]))
        elements.append(table)
        elements.append(Spacer(1,12))

    # Missing Skills Table
    if missing:
        missing_data = [["Missing Skills"]] + [[skill] for skill in missing]
        table = Table(missing_data)
        table.setStyle(TableStyle([
            ('BACKGROUND',(0,0),(-1,0),colors.red),
            ('TEXTCOLOR',(0,0),(-1,0),colors.white),
            ('ALIGN',(0,0),(-1,-1),'CENTER'),
            ('BOX',(0,0),(-1,-1),1,colors.black)
        ]))
        elements.append(table)
        elements.append(Spacer(1,12))

    # Recommendations
    if missing:
        elements.append(Paragraph("<b>Recommendations:</b>", styles['Heading2']))
        for skill in missing:
            elements.append(Paragraph(f"- Learn {skill}", styles['Normal']))

    doc.build(elements)

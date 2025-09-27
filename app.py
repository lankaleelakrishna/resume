from flask import Flask, render_template, request, url_for
import os
from utils import extract_text_from_pdf, calculate_similarity, compare_skills, generate_plotly_chart, generate_pdf_report

app = Flask(__name__)

UPLOAD_FOLDER = os.path.join('static', 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route("/", methods=["GET","POST"])
def home():
    if request.method == "POST":
        jd_text = request.form["jd"]
        resume_file = request.files["resume"]

        # Save resume
        resume_path = os.path.join(UPLOAD_FOLDER, resume_file.filename)
        resume_file.save(resume_path)

        # Analyze resume
        resume_text = extract_text_from_pdf(resume_path)
        score = calculate_similarity(resume_text, jd_text)
        matched, missing = compare_skills(resume_text, jd_text)

        # Generate interactive Plotly chart JSON
        chart_json = generate_plotly_chart(matched, missing)

        # Generate PDF report
        report_path = os.path.join(UPLOAD_FOLDER, "report.pdf")
        generate_pdf_report(report_path, score, matched, missing)

        return render_template("result.html",
                               score=score,
                               matched=matched,
                               missing=missing,
                               chart_json=chart_json,
                               report_file=f"static/uploads/report.pdf")
    return render_template("index.html")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)

from flask import Flask, render_template, request
import google.generativeai as genai
import os
import PyPDF2
import markdown

app = Flask(__name__)

# ✅ Set API key correctly (no colon at the end)
os.environ["GOOGLE_API_KEY"] = "AIzaSyAd7jo59wqrLsKTFJfZaVGS9PvaS-_IYgY"
genai.configure(api_key=os.environ["GOOGLE_API_KEY"])

# ✅ Initialize Gemini model properly
model = genai.GenerativeModel("gemini-pro-latest")


# ---------- Helper Functions ----------

def predict_fake_or_real_email_content(text):
    prompt = f"""
    You are an AI trained to detect phishing or scam emails.
    Analyze the following email content and say whether it appears REAL or FAKE.
    
    EMAIL CONTENT:
    {text}
    """
    response = model.generate_content(prompt)
    return response.text if response else "Error generating response."


def url_detection(url):
    prompt = f"""
    Analyze the following URL and predict if it looks suspicious or safe:
    
    URL: {url}
    """
    response = model.generate_content(prompt)
    return response.text if response else "Error generating response."


# ---------- Routes ----------

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/scam", methods=['GET', 'POST'])
def detect_scam():
    if request.method == 'POST':
        if "file" not in request.files:
            return render_template("index.html", message="No file uploaded")

        file = request.files["file"]
        extracted_text = ""

        if file.filename.endswith(".pdf"):
            pdf_reader = PyPDF2.PdfReader(file)
            extracted_text = " ".join(
                [page.extract_text() for page in pdf_reader.pages if page.extract_text()]
            )
        elif file.filename.endswith(".txt"):
            extracted_text = file.read().decode("utf-8")
        else:
            return render_template("index.html", message="Unsupported file format")

        if not extracted_text.strip():
            return render_template("index.html", message="File is empty or no text could be extracted")

        message = predict_fake_or_real_email_content(extracted_text)
        html_output = markdown.markdown(message)
        return render_template("index.html", message=message)

    return render_template("index.html")


@app.route("/product", methods=['GET', 'POST'])
def url_predict():
    if request.method == 'POST':
        url = request.form.get("url", "").strip()

        if not url.startswith(("http://", "https://")):
            return render_template("index.html", message="Invalid URL format")

        classification = url_detection(url)
        html_output = markdown.markdown(classification)
        return render_template("index.html", input_url=url, predicted_class=classification)

    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)

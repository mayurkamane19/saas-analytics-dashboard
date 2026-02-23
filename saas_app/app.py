import os
import pandas as pd
from flask import Flask, render_template, request, redirect, url_for, send_file

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ======================
# LOAD DATASET
# ======================
def load_dataset(path):

    if path.lower().endswith(".csv"):
        df = pd.read_csv(path)

    elif path.lower().endswith(".xlsx"):
        df = pd.read_excel(path, engine="openpyxl")

    else:
        raise ValueError("Unsupported file format")

    return df


# ======================
# HOME
# ======================
@app.route("/")
def home():
    return redirect("/upload")


# ======================
# UPLOAD
# ======================
@app.route("/upload", methods=["GET", "POST"])
def upload():

    if request.method == "POST":
        file = request.files["file"]

        if file.filename == "":
            return redirect(request.url)

        path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(path)

        return redirect(url_for("dashboard", filename=file.filename))

    return render_template("upload.html")


# ======================
# DASHBOARD
# ======================
@app.route("/dashboard")
def dashboard():

    filename = request.args.get("filename")

    if not filename:
        return redirect("/upload")

    path = os.path.join(UPLOAD_FOLDER, filename)
    df = load_dataset(path)

    rows = df.shape[0]
    cols = df.shape[1]
    missing = int(df.isna().sum().sum())

    # numeric columns for charts
    numeric_cols = df.select_dtypes(include="number").columns.tolist()

    # chart data sample
    chart_data = {}
    for col in numeric_cols[:5]:
        chart_data[col] = df[col].dropna().head(20).tolist()

    preview = df.head(50).to_html(classes="table table-striped", index=False)

    return render_template(
        "dashboard.html",
        rows=rows,
        cols=cols,
        missing=missing,
        filename=filename,
        preview=preview,
        numeric_cols=numeric_cols,
        chart_data=chart_data
    )


# ======================
# DOWNLOAD CSV
# ======================
@app.route("/download")
def download():

    filename = request.args.get("filename")
    path = os.path.join(UPLOAD_FOLDER, filename)

    df = load_dataset(path)

    csv_path = "temp.csv"
    df.to_csv(csv_path, index=False)

    return send_file(csv_path, as_attachment=True)


# ======================
# RUN
# ======================
if __name__ == "__main__":
    app.run(debug=True)
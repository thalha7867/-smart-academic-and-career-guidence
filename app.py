from flask import Flask, render_template, request, redirect
import pandas as pd
import os

app = Flask(__name__)

EXCEL_FILE = "students.xlsx"

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/start")
def start():
    return render_template("register.html")

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']

        df = pd.read_excel(EXCEL_FILE)
        new_row = {'Name': name, 'Email': email}
        df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
        df.to_excel(EXCEL_FILE, index=False)

        return render_template("interest_test.html")

    return render_template("register.html")



INTEREST_FILE = "interest_scores.xlsx"

@app.route("/interest-test")
def interest_test():
    return render_template("interest_test.html")

@app.route("/submit-interest-test", methods=["POST"])
def submit_interest_test():
    # Each answer gives 1 point if "yes"
    score = 0
    for key in request.form:
        if request.form[key] == "yes":
            score += 1

    email = request.form["email"]

    new_data = {
        "email": email,
        "interest_score": score
    }

    if os.path.exists(INTEREST_FILE):
        df = pd.read_excel( EXCEL_FILE)
        df = pd.concat([df, pd.DataFrame([new_data])], ignore_index=True)
    else:
        df = pd.DataFrame([new_data])

    df.to_excel(INTEREST_FILE, index=False)

    return redirect("/aptitude-test")

APTITUDE_FILE = "aptitude_scores.xlsx"

@app.route("/aptitude-test")
def aptitude_test():
    return render_template("aptitude_test.html")

@app.route("/submit-aptitude-test", methods=["POST"])
def submit_aptitude_test():
    score = 0

    # correct answers
    correct_answers = {
        "q1": "b",
        "q2": "a",
        "q3": "c"
    }

    for q, ans in correct_answers.items():
        if request.form.get(q) == ans:
            score += 1

    email = request.form["email"]

    new_data = {
        "email": email,
        "aptitude_score": score
    }

    if os.path.exists(APTITUDE_FILE):
        df = pd.read_excel(APTITUDE_FILE)
        df = pd.concat([df, pd.DataFrame([new_data])], ignore_index=True)
    else:
        df = pd.DataFrame([new_data])

    df.to_excel(APTITUDE_FILE, index=False)

    return f"Aptitude Test Completed. Your Score: {score}"

FINAL_FILE = "final_results.xlsx"

@app.route("/final-result", methods=["POST"])
def final_result():
    email = request.form["email"]
    academic_score = int(request.form["academic"])

    interest_df = pd.read_excel("interest_scores.xlsx")
    aptitude_df = pd.read_excel("aptitude_scores.xlsx")

    interest_score = interest_df.loc[interest_df["email"] == email, "interest_score"].values[0]
    aptitude_score = aptitude_df.loc[aptitude_df["email"] == email, "aptitude_score"].values[0]

    # Simple rule-based logic
    if interest_score >= 3 and aptitude_score >= 2 and academic_score >= 70:
        field = "Computer Science / IT"
    elif academic_score >= 70:
        field = "Engineering / Science"
    elif interest_score >= 3:
        field = "Creative / Design"
    else:
        field = "Commerce / Management"

    result = {
        "email": email,
        "interest_score": interest_score,
        "aptitude_score": aptitude_score,
        "academic_score": academic_score,
        "recommended_field": field
    }

    if os.path.exists(FINAL_FILE):
        df = pd.read_excel(FINAL_FILE)
        df = pd.concat([df, pd.DataFrame([result])], ignore_index=True)
    else:
        df = pd.DataFrame([result])

    df.to_excel(FINAL_FILE, index=False)

    return render_template("final_result.html", result=result)

if __name__ == "__main__":
    app.run(debug=True)
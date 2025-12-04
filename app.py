from flask import Flask, render_template, request, redirect
from database import create_tables, get_connection

app = Flask(__name__)
create_tables()


# ------------------ HOME PAGE ------------------
@app.route("/")
def home():
    return render_template("index.html")


# ------------------ ADD STUDENT ------------------
@app.route("/add-student", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        name = request.form["name"]
        class_name = request.form["class"]
        section = request.form["section"]

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("INSERT INTO students (name, class, section) VALUES (?, ?, ?)",
                    (name, class_name, section))
        conn.commit()
        conn.close()

        return redirect("/view-students")

    return render_template("add_student.html")


# ------------------ VIEW STUDENTS ------------------
@app.route("/view-students")
def view_students():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM students")
    data = cur.fetchall()
    conn.close()

    return render_template("view_students.html", students=data)


# ------------------ ADD MARKS ------------------
@app.route("/add-marks", methods=["GET", "POST"])
def add_marks():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM students")
    students = cur.fetchall()
    conn.close()

    if request.method == "POST":
        student_id = request.form["student_id"]
        subject = request.form["subject"]
        marks = int(request.form["marks"])
        max_marks = int(request.form["max_marks"])

        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO marks (student_id, subject, marks, max_marks) VALUES (?, ?, ?, ?)",
            (student_id, subject, marks, max_marks))
        conn.commit()
        conn.close()

        return redirect("/view-marks")

    return render_template("add_marks.html", students=students)


# ------------------ VIEW MARKS ------------------
@app.route("/view-marks")
def view_marks():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
    SELECT students.name, students.class, marks.subject, marks.marks, marks.max_marks
    FROM marks
    JOIN students ON marks.student_id = students.student_id
    """)
    data = cur.fetchall()
    conn.close()

    return render_template("view_marks.html", marks=data)


# ------------------ ANALYSIS ------------------
@app.route("/analysis")
def analysis():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    SELECT students.name, SUM(marks.marks), SUM(marks.max_marks)
    FROM marks
    JOIN students ON marks.student_id = students.student_id
    GROUP BY marks.student_id
    """)

    data = cur.fetchall()
    conn.close()

    result = []

    for row in data:
        name = row[0]
        total = row[1]
        max_total = row[2]
        percent = (total / max_total) * 100

        if percent >= 90:
            grade = "A"
        elif percent >= 75:
            grade = "B"
        elif percent >= 60:
            grade = "C"
        elif percent >= 40:
            grade = "D"
        else:
            grade = "F"

        result.append((name, total, max_total, round(percent, 2), grade))

    return render_template("analysis.html", results=result)


# ------------------ MAIN ------------------
if __name__ == "__main__":
    app.run(debug=True)

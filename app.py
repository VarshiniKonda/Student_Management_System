import os

from flask import Flask, flash, redirect, render_template, request, url_for

from student import (
    StudentError,
    add_student,
    delete_student,
    get_all_students,
    search_student,
)
from storage import StorageError


def create_app(csv_path=None):
    """Create and configure the Flask application."""
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get(
        "FLASK_SECRET_KEY", "dev-local-change-me"
    )
    app.config["CSV_PATH"] = csv_path or os.path.join(
        app.root_path, "students.csv"
    )

    @app.route("/")
    def dashboard():
        try:
            students = get_all_students(app.config["CSV_PATH"])
        except StorageError as error:
            flash(str(error), "error")
            students = []

        return render_template(
            "dashboard.html",
            total_students=len(students),
            recent_students=list(reversed(students[-5:])),
        )

    @app.route("/students")
    def students():
        try:
            records = get_all_students(app.config["CSV_PATH"])
        except StorageError as error:
            flash(str(error), "error")
            records = []

        return render_template("students.html", students=records)

    @app.route("/students/add", methods=["GET", "POST"])
    def add_student_page():
        if request.method == "POST":
            try:
                add_student(
                    request.form.get("name", ""),
                    request.form.get("roll_number", ""),
                    request.form.get("marks", ""),
                    app.config["CSV_PATH"],
                )
            except (StudentError, StorageError) as error:
                flash(str(error), "error")
                return (
                    render_template(
                        "add_student.html",
                        form_data=request.form,
                    ),
                    400,
                )

            flash("Student added successfully.", "success")
            return redirect(url_for("students"))

        return render_template("add_student.html", form_data={})

    @app.route("/students/search", methods=["GET", "POST"])
    def search_student_page():
        result = None
        searched = False
        roll_number = ""

        if request.method == "POST":
            searched = True
            roll_number = request.form.get("roll_number", "").strip()
            try:
                result = search_student(
                    roll_number, app.config["CSV_PATH"]
                )
            except StorageError as error:
                flash(str(error), "error")

        return render_template(
            "search.html",
            result=result,
            searched=searched,
            roll_number=roll_number,
        )

    @app.route("/students/delete", methods=["POST"])
    def delete_student_route():
        roll_number = request.form.get("roll_number", "").strip()
        try:
            deleted = delete_student(
                roll_number, app.config["CSV_PATH"]
            )
        except (StudentError, StorageError) as error:
            flash(str(error), "error")
            return redirect(url_for("students"))

        if deleted:
            flash("Student deleted successfully.", "success")
        else:
            flash("Student was not found.", "error")

        return redirect(url_for("students"))

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)

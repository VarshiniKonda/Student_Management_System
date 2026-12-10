from storage import read_students, write_students


class StudentError(Exception):
    """Raised for invalid student input or an unavailable student."""


def _clean_text(value):
    return "" if value is None else str(value).strip()


def validate_student(name, roll_number, marks):
    """Validate and normalize student input."""
    clean_name = _clean_text(name)
    clean_roll = _clean_text(roll_number)
    clean_marks = _clean_text(marks)
    errors = []

    if not clean_name:
        errors.append("Student name is required.")
    if not clean_roll:
        errors.append("Roll number is required.")
    if not clean_marks:
        errors.append("Marks are required.")
        return {
            "name": clean_name,
            "roll_number": clean_roll,
            "marks": clean_marks,
        }, errors

    try:
        numeric_marks = float(clean_marks)
    except ValueError:
        errors.append("Marks must be numeric.")
    else:
        if numeric_marks < 0 or numeric_marks > 100:
            errors.append("Marks must be between 0 and 100.")

    return {
        "name": clean_name,
        "roll_number": clean_roll,
        "marks": clean_marks,
    }, errors


def add_student(name, roll_number, marks, csv_path):
    """Add a validated student to the CSV file."""
    record, errors = validate_student(name, roll_number, marks)
    if errors:
        raise StudentError(" ".join(errors))

    students = read_students(csv_path)
    if any(
        student["Roll Number"] == record["roll_number"]
        for student in students
    ):
        raise StudentError("A student with this roll number already exists.")

    students.append(
        {
            "Name": record["name"],
            "Roll Number": record["roll_number"],
            "Marks": record["marks"],
        }
    )
    write_students(students, csv_path)
    return students[-1]


def delete_student(roll_number, csv_path):
    """Delete a student by roll number and return whether it was found."""
    clean_roll = _clean_text(roll_number)
    if not clean_roll:
        raise StudentError("Roll number is required.")

    students = read_students(csv_path)
    remaining = [
        student
        for student in students
        if student["Roll Number"] != clean_roll
    ]
    if len(remaining) == len(students):
        return False

    write_students(remaining, csv_path)
    return True


def search_student(roll_number, csv_path):
    """Return a matching student or None."""
    clean_roll = _clean_text(roll_number)
    if not clean_roll:
        raise StudentError("Roll number is required.")

    for student in read_students(csv_path):
        if student["Roll Number"] == clean_roll:
            return student
    return None


def get_all_students(csv_path):
    """Return all students from the CSV file."""
    return read_students(csv_path)

import csv
import os
import tempfile


CSV_HEADERS = ["Name", "Roll Number", "Marks"]


class StorageError(Exception):
    """Raised when the CSV storage cannot be safely read or written."""


def _path_string(csv_path):
    return os.fspath(csv_path)


def ensure_csv(csv_path):
    """Create a CSV file with headers if it does not exist."""
    path = _path_string(csv_path)
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)

    if not os.path.exists(path):
        _write_csv(path, [])
    elif os.path.getsize(path) == 0:
        _write_csv(path, [])


def read_students(csv_path):
    """Read and validate all students without overwriting bad data."""
    path = _path_string(csv_path)
    ensure_csv(path)

    try:
        with open(path, "r", encoding="utf-8-sig", newline="") as csv_file:
            reader = csv.reader(csv_file)
            try:
                header = next(reader)
            except StopIteration:
                raise StorageError(
                    "The student CSV file is empty or invalid."
                )

            if header != CSV_HEADERS:
                raise StorageError(
                    "The student CSV header is invalid. Expected: "
                    "Name,Roll Number,Marks."
                )

            students = []
            for line_number, row in enumerate(reader, start=2):
                if len(row) != 3:
                    raise StorageError(
                        "The student CSV is corrupted at line "
                        f"{line_number}."
                    )
                name, roll_number, marks = row
                if not name.strip() or not roll_number.strip():
                    raise StorageError(
                        "The student CSV has an empty required value "
                        f"at line {line_number}."
                    )
                try:
                    numeric_marks = float(marks)
                except ValueError:
                    raise StorageError(
                        "The student CSV has invalid marks "
                        f"at line {line_number}."
                    )
                if numeric_marks < 0 or numeric_marks > 100:
                    raise StorageError(
                        "The student CSV has out-of-range marks "
                        f"at line {line_number}."
                    )

                students.append(
                    {
                        "Name": name,
                        "Roll Number": roll_number,
                        "Marks": marks,
                    }
                )
            return students
    except (OSError, UnicodeError, csv.Error) as error:
        raise StorageError(
            f"Unable to read the student CSV file safely: {error}"
        )


def write_students(students, csv_path):
    """Atomically write all student records to a CSV file."""
    path = _path_string(csv_path)
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)

    try:
        _write_csv(path, students)
    except (OSError, csv.Error) as error:
        raise StorageError(
            f"Unable to update the student CSV file safely: {error}"
        )


def _write_csv(path, students):
    """Write a CSV file through a temporary file and atomic replace."""
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(
            "w",
            encoding="utf-8",
            newline="",
            dir=os.path.dirname(os.path.abspath(path)),
            delete=False,
        ) as temp_file:
            temp_path = temp_file.name
            writer = csv.writer(temp_file)
            writer.writerow(CSV_HEADERS)
            for student in students:
                writer.writerow(
                    [
                        student["Name"],
                        student["Roll Number"],
                        student["Marks"],
                    ]
                )
            temp_file.flush()
            os.fsync(temp_file.fileno())

        os.replace(temp_path, path)
    except Exception:
        if temp_path and os.path.exists(temp_path):
            os.unlink(temp_path)
        raise

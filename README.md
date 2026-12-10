# Student Management System

A complete browser-based Flask application for managing student records in a CSV file.

## Features

- Dashboard with live total and recent students
- Add, list, search, and delete students
- CSV-only permanent storage
- Required-field, numeric marks, range, and duplicate-roll validation
- Flash success and error messages
- Responsive secondary-blue-and-white administration dashboard
- Automated unit and Flask route tests

## Technologies

- Python 3
- Flask
- Jinja2
- HTML5, CSS3, and JavaScript
- Python `csv` module

## Project Structure

```text
Student_Management_System/
|-- app.py
|-- student.py
|-- storage.py
|-- students.csv
|-- requirements.txt
|-- README.md
|-- .gitignore
|-- templates/
|   |-- base.html
|   |-- dashboard.html
|   |-- students.html
|   |-- add_student.html
|   `-- search.html
|-- static/
|   |-- css/
|   |   `-- style.css
|   `-- js/
|       `-- script.js
`-- tests/
    `-- test_student.py
```

## Installation

Open PowerShell in the project folder and run:

```powershell
pip install -r requirements.txt
```

## Run the Website

```powershell
python app.py
```

Open <http://127.0.0.1:5000>.

The application uses `FLASK_SECRET_KEY` when provided. If it is absent, it uses a clearly marked local development fallback. Set a private secret key in production:

```powershell
$env:FLASK_SECRET_KEY = "replace-with-a-private-random-value"
```

## Run Tests

```powershell
python -m unittest discover -s tests -v
```

Tests use temporary CSV files and do not modify the application `students.csv`.

## CSV Storage

The permanent data source is `students.csv`, with this exact header:

```text
Name,Roll Number,Marks
```

The application creates the file when missing, validates existing records, and writes updates atomically. Invalid or corrupted existing CSV data is reported instead of silently overwritten.

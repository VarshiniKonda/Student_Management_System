import csv
import os
import tempfile
import unittest

from app import create_app
from student import (
    StudentError,
    add_student,
    delete_student,
    search_student,
)
from storage import CSV_HEADERS, StorageError, read_students


class StudentTestCase(unittest.TestCase):
    def setUp(self):
        self.temp_directory = tempfile.TemporaryDirectory()
        self.csv_path = os.path.join(
            self.temp_directory.name, "students.csv"
        )

    def tearDown(self):
        self.temp_directory.cleanup()

    def test_add_student_successfully(self):
        add_student("Asha Patel", "R001", "88", self.csv_path)
        self.assertEqual(read_students(self.csv_path)[0]["Name"], "Asha Patel")

    def test_delete_student_successfully(self):
        add_student("Asha Patel", "R001", "88", self.csv_path)
        self.assertTrue(delete_student("R001", self.csv_path))
        self.assertEqual(read_students(self.csv_path), [])

    def test_search_existing_student(self):
        add_student("Asha Patel", "R001", "88", self.csv_path)
        result = search_student("R001", self.csv_path)
        self.assertEqual(result["Marks"], "88")

    def test_search_non_existing_student(self):
        self.assertIsNone(search_student("R999", self.csv_path))

    def test_duplicate_roll_number_is_rejected(self):
        add_student("Asha Patel", "R001", "88", self.csv_path)
        with self.assertRaises(StudentError):
            add_student("Neha Shah", "R001", "91", self.csv_path)

    def test_invalid_marks_are_rejected(self):
        with self.assertRaises(StudentError):
            add_student("Asha Patel", "R001", "101", self.csv_path)

    def test_missing_required_fields_are_rejected(self):
        with self.assertRaises(StudentError):
            add_student("", "R001", "88", self.csv_path)
        with self.assertRaises(StudentError):
            add_student("Asha Patel", "", "88", self.csv_path)
        with self.assertRaises(StudentError):
            add_student("Asha Patel", "R001", "", self.csv_path)

    def test_records_are_saved_permanently_in_csv(self):
        add_student("Asha Patel", "R001", "88", self.csv_path)
        with open(self.csv_path, "r", encoding="utf-8", newline="") as csv_file:
            rows = list(csv.reader(csv_file))
        self.assertEqual(rows[0], CSV_HEADERS)
        self.assertEqual(rows[1], ["Asha Patel", "R001", "88"])

    def test_adding_preserves_existing_records(self):
        add_student("Asha Patel", "R001", "88", self.csv_path)
        add_student("Neha Shah", "R002", "91", self.csv_path)
        records = read_students(self.csv_path)
        self.assertEqual(
            [record["Roll Number"] for record in records],
            ["R001", "R002"],
        )

    def test_deleting_preserves_other_records(self):
        add_student("Asha Patel", "R001", "88", self.csv_path)
        add_student("Neha Shah", "R002", "91", self.csv_path)
        delete_student("R001", self.csv_path)
        records = read_students(self.csv_path)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["Roll Number"], "R002")

    def test_corrupt_csv_is_reported_without_overwrite(self):
        corrupt_data = "Wrong,Header\nAsha,R001,88\n"
        with open(self.csv_path, "w", encoding="utf-8", newline="") as csv_file:
            csv_file.write(corrupt_data)

        with self.assertRaises(StorageError):
            read_students(self.csv_path)

        with open(self.csv_path, "r", encoding="utf-8", newline="") as csv_file:
            self.assertEqual(csv_file.read(), corrupt_data)


class FlaskRouteTestCase(unittest.TestCase):
    def setUp(self):
        self.temp_directory = tempfile.TemporaryDirectory()
        self.csv_path = os.path.join(
            self.temp_directory.name, "students.csv"
        )
        self.app = create_app(self.csv_path)
        self.app.config.update(TESTING=True)
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp_directory.cleanup()

    def test_dashboard_loads(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Dashboard", response.data)

    def test_add_student_page_loads(self):
        response = self.client.get("/students/add")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Add a New Student", response.data)

    def test_all_students_page_loads(self):
        response = self.client.get("/students")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"All Students", response.data)

    def test_search_page_loads(self):
        response = self.client.get("/students/search")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Search by Roll Number", response.data)

    def test_add_student_through_form(self):
        response = self.client.post(
            "/students/add",
            data={"name": "Asha Patel", "roll_number": "R001", "marks": "88"},
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Asha Patel", response.data)
        self.assertEqual(read_students(self.csv_path)[0]["Marks"], "88")

    def test_delete_student_through_application(self):
        add_student("Asha Patel", "R001", "88", self.csv_path)
        response = self.client.post(
            "/students/delete",
            data={"roll_number": "R001"},
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(read_students(self.csv_path), [])


if __name__ == "__main__":
    unittest.main()

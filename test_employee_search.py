import unittest

from employee_search import (
    EmployeeSearchNotFoundError,
    EmployeeSearchUnavailableError,
    InvalidSearchInputError,
    search_employees,
)


EMPLOYEES = [
    {"name": "山田 太郎", "work_email": "yamada@example.co.jp", "department": "営業部"},
    {"name": "山田 花子", "work_email": "yamada-h@example.co.jp", "department": "営業部"},
    {"name": "佐藤 太郎", "work_email": "sato@example.co.jp", "department": "開発部"},
]


class EmployeeSearchTests(unittest.TestCase):
    def source(self, department: str):
        return EMPLOYEES

    def test_searches_only_the_authorized_department(self):
        result = search_employees("山田", "営業部", self.source)

        self.assertEqual(
            result,
            [
                {"name": "山田 太郎", "work_email": "yamada@example.co.jp"},
                {"name": "山田 花子", "work_email": "yamada-h@example.co.jp"},
            ],
        )

    def test_rejects_invalid_input(self):
        with self.assertRaises(InvalidSearchInputError):
            search_employees(" ", "営業部", self.source)

        with self.assertRaises(InvalidSearchInputError):
            search_employees("a" * 101, "営業部", self.source)

    def test_distinguishes_no_matches(self):
        with self.assertRaises(EmployeeSearchNotFoundError):
            search_employees("佐藤", "営業部", self.source)

    def test_distinguishes_search_outage(self):
        def failing_source(department: str):
            raise ConnectionError("database unavailable")

        with self.assertRaises(EmployeeSearchUnavailableError):
            search_employees("山田", "営業部", failing_source)

    def test_limits_results_to_100(self):
        many_employees = [
            {"name": f"山田{i}", "work_email": f"user{i}@example.co.jp", "department": "営業部"}
            for i in range(150)
        ]

        result = search_employees("山田", "営業部", lambda department: many_employees)
        self.assertEqual(len(result), 100)


if __name__ == "__main__":
    unittest.main()

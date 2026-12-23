from typing import TypedDict


class Employee(TypedDict):
    employee_id: str
    name: str
    department: str


def search_employees(employees: list[Employee], query: str) -> list[Employee]:
    """名前・社員番号・部署から社員を大文字小文字を区別せず部分一致で検索する。"""
    search_term = query.strip().casefold()
    if not search_term:
        return []

    return [
        employee
        for employee in employees
        if any(
            search_term in employee[field].casefold()
            for field in ("employee_id", "name", "department")
        )
    ]

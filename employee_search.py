from collections.abc import Callable, Iterable
from typing import TypedDict


MIN_QUERY_LENGTH = 1
MAX_QUERY_LENGTH = 100
MAX_RESULTS = 100


class EmployeeRecord(TypedDict):
    name: str
    work_email: str
    department: str


class EmployeeSearchResult(TypedDict):
    name: str
    work_email: str


class InvalidSearchInputError(ValueError):
    """検索文字列が要件外であることを示す。"""


class EmployeeSearchNotFoundError(LookupError):
    """検索対象が見つからないことを示す。"""


class EmployeeSearchUnavailableError(RuntimeError):
    """社員検索基盤の障害を示す。"""


def search_employees(
    query: str,
    authorized_department: str,
    employee_source: Callable[[str], Iterable[EmployeeRecord]],
) -> list[EmployeeSearchResult]:
    """ログイン社員の部署内から氏名を最大100件検索する。

    authorized_departmentは認証済みセッションからサーバー側で取得する。
    返却値には氏名と業務用メール以外を含めない。
    """
    if not isinstance(query, str):
        raise InvalidSearchInputError("検索文字列を指定してください")

    search_term = query.strip()
    if not MIN_QUERY_LENGTH <= len(search_term) <= MAX_QUERY_LENGTH:
        raise InvalidSearchInputError(
            f"検索文字列は{MIN_QUERY_LENGTH}〜{MAX_QUERY_LENGTH}文字で指定してください"
        )

    if not isinstance(authorized_department, str) or not authorized_department.strip():
        raise EmployeeSearchUnavailableError("検索権限情報を取得できません")

    normalized_department = authorized_department.strip().casefold()
    normalized_query = search_term.casefold()

    try:
        records = employee_source(normalized_department)
    except Exception as error:
        raise EmployeeSearchUnavailableError("社員検索基盤で障害が発生しました") from error

    matches: list[EmployeeSearchResult] = []
    try:
        for employee in records:
            if employee["department"].strip().casefold() != normalized_department:
                continue
            if normalized_query not in employee["name"].strip().casefold():
                continue

            matches.append(
                {
                    "name": employee["name"].strip(),
                    "work_email": employee["work_email"].strip(),
                }
            )
            if len(matches) == MAX_RESULTS:
                break
    except (KeyError, TypeError, AttributeError) as error:
        raise EmployeeSearchUnavailableError("社員検索データを処理できません") from error

    if not matches:
        raise EmployeeSearchNotFoundError("該当する社員が見つかりません")

    return matches

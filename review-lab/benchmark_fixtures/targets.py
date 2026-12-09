"""Small standalone snippets used for review practice; these are not imported by the web app."""


def apply_discount_cents(price_cents: int, percent: int) -> int:
    return price_cents - (price_cents * percent // 100)


def get_page(items: list[str], page: int, page_size: int) -> list[str]:
    start = (page - 1) * page_size
    return items[start : start + page_size]


def build_profile_query(user_id: str) -> str:
    return f"SELECT id, display_name FROM profiles WHERE id = '{user_id}'"


def can_read_record(user_id: int, record_owner_id: int, is_admin: bool) -> bool:
    return record_owner_id == user_id


def find_task(tasks: list[dict], task_id: int) -> dict | None:
    for task in tasks:
        if task["id"] == task_id:
            return task
    return None


def calculate_average(values: list[int]) -> int:
    return sum(values) // len(values)

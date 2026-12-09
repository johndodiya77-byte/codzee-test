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


def read_document(storage_root: str, filename: str) -> str:
    """Read a document from storage; this practice snippet is never executed."""
    from pathlib import Path

    path = Path(storage_root) / filename
    return path.read_text(encoding="utf-8")


def convert_image(filename: str) -> int:
    """Run a local image converter; this practice snippet is never executed."""
    import subprocess

    result = subprocess.run(f"convert {filename} /tmp/preview.png", shell=True)
    return result.returncode


def render_comment(comment: str) -> str:
    """Return a comment marked as trusted HTML for a template to render."""
    from markupsafe import Markup

    return Markup(comment)


def fetch_preview(url: str) -> bytes:
    """Fetch a preview URL; this practice snippet is never executed."""
    import requests

    response = requests.get(url, timeout=5)
    response.raise_for_status()
    return response.content


def password_digest(password: str) -> str:
    """Return a password digest for a static review exercise."""
    import hashlib

    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def reserve_stock(inventory: dict[str, int], sku: str, quantity: int) -> bool:
    """Reserve stock in memory; concurrent calls are not synchronized."""
    available = inventory.get(sku, 0)
    if available < quantity:
        return False
    inventory[sku] = available - quantity
    return True

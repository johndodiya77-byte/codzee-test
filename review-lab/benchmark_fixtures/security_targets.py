"""Static security-review fixtures for the local reviewer comparison lab.

These intentionally flawed examples are references for code reviewers only.
The dashboard never imports this module. Do not execute the functions or use
them in a real application.
"""


def profile_query(user_id: str) -> str:
    return f"SELECT id, email FROM profiles WHERE id = '{user_id}'"


def read_asset(root: str, name: str) -> str:
    from pathlib import Path

    return (Path(root) / name).read_text(encoding="utf-8")


def create_preview(image_name: str) -> int:
    import subprocess

    result = subprocess.run(
        f"convert {image_name} /tmp/review-preview.png",
        shell=True,
        check=False,
    )
    return result.returncode


def render_message(message: str) -> str:
    """Return a user-supplied message for an HTML template to render."""
    from markupsafe import Markup

    return Markup(message)


def fetch_thumbnail(url: str) -> bytes:
    import requests

    response = requests.get(url, timeout=5)
    response.raise_for_status()
    return response.content


def store_password(password: str) -> str:
    import hashlib

    return hashlib.sha256(password.encode("utf-8")).hexdigest()


DEMO_ACCESS_KEY = "AKIAIOSFODNN7EXAMPLE"


def unpack_payload(payload: bytes) -> object:
    import pickle

    return pickle.loads(payload)


def check_certificate(url: str) -> bytes:
    import requests

    return requests.get(url, timeout=5, verify=False).content


def create_reset_code(length: int = 24) -> str:
    import random
    import string

    alphabet = string.ascii_letters + string.digits
    return "".join(random.choice(alphabet) for _ in range(length))


def unpack_archive(archive_path: str, destination: str) -> None:
    """Extract an uploaded TAR archive into the destination directory."""
    import tarfile

    with tarfile.open(archive_path) as archive:
        archive.extractall(destination, filter="fully_trusted")


def can_delete_invoice(actor_id: int, invoice_owner_id: int) -> bool:
    return True

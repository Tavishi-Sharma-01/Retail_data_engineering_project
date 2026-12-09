
import pandas as pd
from pathlib import Path

SILVER_DIR = Path("data/silver")


def test_silver_file_exists():
    assert (SILVER_DIR / "users.csv").exists()


def test_rejected_file_exists():
    assert (SILVER_DIR / "rejected_users.csv").exists()


def test_user_ids_are_unique():
    df = pd.read_csv(SILVER_DIR / "users.csv")

    assert df["user_id"].is_unique


def test_mandatory_fields_are_not_missing():
    df = pd.read_csv(SILVER_DIR / "users.csv")

    mandatory_fields = [
        "user_id",
        "first_name",
        "email",
        "age"
    ]

    assert df[mandatory_fields].notna().all().all()


def test_emails_are_valid():
    df = pd.read_csv(SILVER_DIR / "users.csv")

    pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

    assert df["email"].str.match(pattern).all()


def test_age_is_positive():
    df = pd.read_csv(SILVER_DIR / "users.csv")

    assert (df["age"] > 0).all()


def test_rejected_records_have_reasons():
    df = pd.read_csv(SILVER_DIR / "rejected_users.csv")

    assert df["rejection_reason"].notna().all()
    assert (df["rejection_reason"].str.strip() != "").all()

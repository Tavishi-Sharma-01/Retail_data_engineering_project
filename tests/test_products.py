from pathlib import Path
import pandas as pd


SILVER_DIR = Path("data/silver")


def test_products_file_exists():
    assert (SILVER_DIR / "products.csv").exists()


def test_rejected_products_file_exists():
    assert (SILVER_DIR / "rejected_products.csv").exists()

def test_product_ids_are_unique():
    df = pd.read_csv(SILVER_DIR / "products.csv")

    assert df["product_id"].is_unique

def test_mandatory_fields_are_not_missing():
    df = pd.read_csv(SILVER_DIR / "products.csv")

    mandatory_columns = [
        "product_id",
        "title",
        "category",
        "price",
        "stock"
    ]

    assert df[mandatory_columns].notna().all().all()
def test_product_prices_are_non_negative():
    df = pd.read_csv(SILVER_DIR / "products.csv")

    assert (df["price"] >= 0).all()

def test_product_stocks_are_non_negative():
    df=pd.read_csv( SILVER_DIR / "products.csv")
    assert (df["stock"] >= 0).all()

def test_product_ratings_are_within_range():
    df = pd.read_csv(SILVER_DIR / "products.csv")

    ratings = df["rating"].dropna()

    assert ratings.between(0, 5).all()
    
def test_rejected_products_have_rejection_reasons():
    df = pd.read_csv(SILVER_DIR / "rejected_products.csv")

    assert df["rejection_reason"].notna().all()
    assert df["rejection_reason"].str.strip().ne("").all()
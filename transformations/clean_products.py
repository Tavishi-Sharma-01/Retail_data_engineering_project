import pandas as pd
import json
from pathlib import Path
from ingestion.pipeline_logger import logger

BRONZE_DIR= Path("data/bronze")
SILVER_DIR = Path("data/silver")

SILVER_DIR.mkdir(parents=True, exist_ok=True)

def clean_products():
    logger.info("Product data cleaning started")

    try:
        with open(BRONZE_DIR / "products.json","r",encoding="utf-8") as file:
            raw_data=json.load(file)

        df = pd.DataFrame(raw_data["products"])

        logger.info(f"Original records received : {len(df)}")

         # Select required columns
        columns = [
            "id", "title", "description", "category",
            "price", "discountPercentage", "rating",
            "stock", "brand", "sku", "availabilityStatus"
        ]

        df=df[columns].copy()
         # Standardize column names
        df.rename(columns={
            "id": "product_id",
            "discountPercentage": "discount_percentage",
            "availabilityStatus": "availability_status"
        }, inplace=True)

        logger.info("Product columns standardized")

                # Remove duplicate product IDs
        duplicate_mask = (
            df["product_id"].notna() &
            df.duplicated(subset=["product_id"], keep="first")
        )

        rejected_duplicates = df[duplicate_mask].copy()
        rejected_duplicates["rejection_reason"] = "Duplicate product_id"

        df = df[~duplicate_mask].copy()

        rejection_reasons = []

        for _, row in df.iterrows():
            reasons = []

            # Product ID validation
            if pd.isna(row["product_id"]):
                reasons.append("Missing product_id")

            # Title validation
            if pd.isna(row["title"]) or str(row["title"]).strip() == "":
                reasons.append("Missing title")

            # Category validation
            if pd.isna(row["category"]) or str(row["category"]).strip() == "":
                reasons.append("Missing category")

            # Price validation
            price = pd.to_numeric(row["price"], errors="coerce")

            if pd.isna(price):
                reasons.append("Missing or invalid price")
            elif price < 0:
                reasons.append("Price cannot be negative")

            # Stock validation
            stock = pd.to_numeric(row["stock"], errors="coerce")

            if pd.isna(stock):
                reasons.append("Missing or invalid stock")
            elif stock < 0:
                reasons.append("Stock cannot be negative")

            # Rating validation
            rating = pd.to_numeric(row["rating"], errors="coerce")

            if pd.notna(row["rating"]):
                if pd.isna(rating) or rating < 0 or rating > 5:
                    reasons.append("Rating must be between 0 and 5")

            rejection_reasons.append(reasons)

        df["rejection_reason"] = rejection_reasons

        # Separate valid and rejected records
        valid_df = df[df["rejection_reason"].apply(len) == 0].copy()
        rejected_df = df[df["rejection_reason"].apply(len) > 0].copy()

        # Clean valid records
        valid_df["title"] = valid_df["title"].str.strip()
        valid_df["category"] = valid_df["category"].str.strip()

        valid_df["price"] = pd.to_numeric(valid_df["price"])
        valid_df["stock"] = pd.to_numeric(valid_df["stock"])
        valid_df["rating"] = pd.to_numeric(valid_df["rating"], errors="coerce")

        valid_df.drop(columns=["rejection_reason"], inplace=True)

        # Combine rejected duplicates with other rejected records
        rejected_duplicates["rejection_reason"] = (
            rejected_duplicates["rejection_reason"].apply(lambda x: [x])
        )

        rejected_df = pd.concat(
            [rejected_df, rejected_duplicates],
            ignore_index=True
        )

        rejected_df["rejection_reason"] = rejected_df[
            "rejection_reason"
        ].apply(lambda reasons: "; ".join(reasons))

        # Save Silver and rejected records
        valid_df.to_csv(SILVER_DIR / "products.csv", index=False)

        rejected_df.to_csv(
            SILVER_DIR / "rejected_products.csv",
            index=False
        )

        logger.info(f"Valid products: {len(valid_df)}")
        logger.info(f"Rejected products: {len(rejected_df)}")

        logger.info("Product data cleaning completed successfully")

    except Exception:
        logger.exception("Product data cleaning failed")
        raise

if __name__ == "__main__":
    clean_products()
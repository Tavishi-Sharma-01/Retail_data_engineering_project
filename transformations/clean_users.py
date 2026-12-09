
import pandas as pd
import json
from pathlib import Path
from ingestion.pipeline_logger import logger

BRONZE_DIR = Path("data/bronze")
SILVER_DIR = Path("data/silver")

SILVER_DIR.mkdir(parents=True, exist_ok=True)


def clean_users():
    logger.info("User data cleaning started")

    try:

            # 1. Read Bronze data
            with open(BRONZE_DIR / "users.json", "r", encoding="utf-8") as file:
                raw_data = json.load(file)

            df = pd.DataFrame(raw_data["users"])

            
            logger.info(f"Original records received: {len(df)}")

            # 2. Select and rename columns
            columns = [
                "id", "firstName", "lastName",
                "age", "gender", "email", "phone"
            ]

            df = df[columns].copy()

            df.rename(columns={
                "id": "user_id",
                "firstName": "first_name",
                "lastName": "last_name"
            }, inplace=True)

            # 3. Identify duplicate IDs
            duplicate_mask = (
                df["user_id"].notna() &
                df.duplicated(subset=["user_id"], keep="first")
            )

            rejected_duplicates = df[duplicate_mask].copy()
            rejected_duplicates["rejection_reason"] = "Duplicate user_id"
            

            df = df[~duplicate_mask].copy()

            # 4. Validate records
            rejection_reasons = []

            email_pattern = (
                r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
            )

            for _, row in df.iterrows():

                reasons = []

                if pd.isna(row["user_id"]):
                    reasons.append("Missing user_id")

                if pd.isna(row["first_name"]) or str(row["first_name"]).strip() == "":
                    reasons.append("Missing first_name")

                email = "" if pd.isna(row["email"]) else str(row["email"]).strip()

                if not email:
                    reasons.append("Missing email")
                elif not pd.Series([email]).str.match(email_pattern).iloc[0]:
                    reasons.append("Invalid email format")

                age = pd.to_numeric(row["age"], errors="coerce")

                if pd.isna(age):
                    reasons.append("Missing or invalid age")
                elif age <= 0:
                    reasons.append("Age must be positive")

                rejection_reasons.append(reasons)

            df["rejection_reason"] = rejection_reasons

            # 5. Separate valid and rejected records
            valid_df = df[df["rejection_reason"].apply(len) == 0].copy()

            rejected_df = df[df["rejection_reason"].apply(len) > 0].copy()

            # 6. Format valid records
            valid_df["age"] = pd.to_numeric(valid_df["age"]).astype(int)
            valid_df["first_name"] = valid_df["first_name"].str.strip()
            valid_df["email"] = valid_df["email"].str.strip()

            valid_df.drop(columns=["rejection_reason"], inplace=True)

            # 7. Save Silver data
            valid_df.to_csv(SILVER_DIR / "users.csv", index=False)

            # 8. Save rejected records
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

            rejected_df.to_csv(
                SILVER_DIR / "rejected_users.csv",
                index=False
            )

            # 9. Print summary

            print("\nSilver and quarantine files created successfully!")
            logger.info(f"Valid records: {len(valid_df)}")
            logger.info(f"Rejected records: {len(rejected_df)}")
            logger.info("User data cleaning completed successfully")
    except Exception:
        logger.exception("User data cleaning failed")
        raise


if __name__ == "__main__":
    clean_users()

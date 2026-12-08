
import requests
import json
from pathlib import Path
from datetime import datetime, timezone

BASE_URL = "https://dummyjson.com"
OUTPUT_DIR = Path("data/bronze")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def extract_data(endpoint, filename, record_key):

    url = f"{BASE_URL}/{endpoint}"

    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()

        data = response.json()

        # Validate API response structure
        if record_key not in data:
            raise ValueError(f"Missing key: {record_key}")

        records = data[record_key]

        if not isinstance(records, list) or not records:
            raise ValueError("No records received")

        # Check required fields
        required_fields = ["id"]

        for record in records:
            for field in required_fields:
                if field not in record:
                    raise ValueError(f"Missing required field: {field}")

        # Check duplicate IDs
        ids = [record["id"] for record in records]

        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate IDs detected")

        # Save raw response
        output_file = OUTPUT_DIR / filename

        with open(output_file, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)

        # Generate ingestion metadata
        metadata = {
            "source": url,
            "filename": filename,
            "extraction_timestamp": datetime.now(timezone.utc).isoformat(),
            "record_count": len(records),
            "status": "SUCCESS"
        }

        metadata_file = OUTPUT_DIR / f"{Path(filename).stem}_metadata.json"

        with open(metadata_file, "w", encoding="utf-8") as file:
            json.dump(metadata, file, indent=4)

        print(f"\nSuccessfully extracted: {endpoint}")
        print(f"Records: {len(records)}")
        print(f"Saved: {output_file}")
        print(f"Metadata: {metadata_file}")

        return data

    except (requests.exceptions.RequestException, ValueError) as error:
        print(f"Extraction or validation failed: {error}")
        raise


if __name__ == "__main__":

    extract_data("users?limit=100", "users.json", "users")
    extract_data("products?limit=100", "products.json", "products")

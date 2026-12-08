
import json
from pathlib import Path

DATA_DIR = Path("data/bronze")


def inspect_json(filename, record_key):

    file_path = DATA_DIR / filename

    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    records = data[record_key]

    print(f"\nInspecting: {filename}")
    print("-" * 40)

    print("Total records:", len(records))
    print("Available fields:", list(records[0].keys()))

    print("\nFirst record:")
    print(json.dumps(records[0], indent=4))


if __name__ == "__main__":

    inspect_json("users.json", "users")
    inspect_json("products.json", "products")

import json
import sys
from pathlib import Path

from pymongo import UpdateOne, ASCENDING, DESCENDING

# Project paths
ROOT_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = ROOT_DIR / "backend"
DATA_DIR = ROOT_DIR / "data"

sys.path.insert(0, str(BACKEND_DIR))

from app.database import db, connect_db, close_db


def load_json(filename):
    file_path = DATA_DIR / filename

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def validate_dataset(restaurants, dishes, intents):
    if len(restaurants) != 120:
        raise ValueError("Expected 120 restaurants")

    if len(dishes) != 3000:
        raise ValueError("Expected 3000 dishes")

    if len(intents) != 40:
        raise ValueError("Expected 40 evaluation intents")

    restaurant_ids = {r["id"] for r in restaurants}
    dish_ids = {d["id"] for d in dishes}

    if len(restaurant_ids) != len(restaurants):
        raise ValueError("Duplicate restaurant IDs found")

    if len(dish_ids) != len(dishes):
        raise ValueError("Duplicate dish IDs found")

    for dish in dishes:
        if dish["restaurant_id"] not in restaurant_ids:
            raise ValueError(
                f"Invalid restaurant reference: {dish['id']}"
            )

    print("Dataset validation successful!")


def seed_restaurants(restaurants):
    operations = [
        UpdateOne(
            {"id": restaurant["id"]},
            {"$set": restaurant},
            upsert=True
        )
        for restaurant in restaurants
    ]

    result = db.restaurants.bulk_write(operations)

    print("Restaurants inserted:", result.upserted_count)
    print("Restaurants updated:", result.modified_count)


def seed_dishes(dishes):
    operations = [
        UpdateOne(
            {"id": dish["id"]},
            {"$set": dish},
            upsert=True
        )
        for dish in dishes
    ]

    result = db.dishes.bulk_write(operations)

    print("Dishes inserted:", result.upserted_count)
    print("Dishes updated:", result.modified_count)


def create_indexes():
    print("\nCreating database indexes...")

    db.restaurants.create_index(
        "id", unique=True
    )

    db.restaurants.create_index([
        ("city", ASCENDING),
        ("is_open", ASCENDING),
        ("cuisine", ASCENDING)
    ])

    db.restaurants.create_index(
        [("rating", DESCENDING)]
    )

    db.dishes.create_index(
        "id", unique=True
    )

    db.dishes.create_index([
        ("restaurant_id", ASCENDING),
        ("veg_type", ASCENDING),
        ("price", ASCENDING)
    ])

    db.dishes.create_index("allergens")
    db.dishes.create_index("jain_friendly")
    db.dishes.create_index("spice_level")
    db.dishes.create_index("prep_minutes")

    print("Database indexes created successfully!")


def verify_database():
    restaurant_count = db.restaurants.count_documents({})
    dish_count = db.dishes.count_documents({})

    print("\n" + "=" * 45)
    print("DATABASE VERIFICATION")
    print("=" * 45)

    print("Restaurants:", restaurant_count)
    print("Dishes:", dish_count)

    print("\nAvailable cities:")
    for city in sorted(db.restaurants.distinct("city")):
        print("-", city)

    if restaurant_count == 120 and dish_count == 3000:
        print("\nDataset seeding completed successfully!")
    else:
        raise RuntimeError(
            "Database counts do not match the expected dataset."
        )


def main():
    try:
        print("=" * 45)
        print("TWIGGY GENIE DATABASE SEEDING")
        print("=" * 45)

        connect_db()

        restaurants = load_json("restaurants.json")
        dishes = load_json("dishes.json")
        intents = load_json("intents.json")

        validate_dataset(restaurants, dishes, intents)

        create_indexes()

        print("\nSeeding restaurants...")
        seed_restaurants(restaurants)

        print("\nSeeding dishes...")
        seed_dishes(dishes)

        verify_database()

    except Exception as error:
        print(
            "Database seeding failed:",
            type(error).__name__
        )
        sys.exit(1)

    finally:
        close_db()


if __name__ == "__main__":
    main()

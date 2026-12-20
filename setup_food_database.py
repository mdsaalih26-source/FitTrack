
import csv
import io
import os
import urllib.request
import zipfile

from main import app, db, FoodItem


DOWNLOAD_URL = (
    "https://fdc.nal.usda.gov/fdc-datasets/"
    "FoodData_Central_sr_legacy_food_csv_2018-04.zip"
)

ZIP_FILE = "usda_foods.zip"


def download_database():
    if os.path.exists(ZIP_FILE):
        print("USDA ZIP already downloaded.")
        return

    print("Downloading USDA food database...")
    urllib.request.urlretrieve(DOWNLOAD_URL, ZIP_FILE)
    print("Download complete.")


def read_csv_from_zip(archive, filename):
    matching_file = next(
        (name for name in archive.namelist()
         if name.lower().endswith("/" + filename.lower())
         or name.lower() == filename.lower()),
        None
    )

    if not matching_file:
        raise FileNotFoundError(
            f"{filename} was not found inside the USDA ZIP."
        )

    raw = archive.read(matching_file)

    return csv.DictReader(
        io.TextIOWrapper(
            io.BytesIO(raw),
            encoding="utf-8-sig",
            errors="replace"
        )
    )


def category_from_name(name):
    value = name.lower()

    if any(word in value for word in ["egg"]):
        return "Eggs"
    if any(word in value for word in ["chicken", "turkey", "duck"]):
        return "Poultry"
    if any(word in value for word in ["beef", "pork", "lamb", "meat"]):
        return "Meat"
    if any(word in value for word in ["fish", "salmon", "tuna", "shrimp"]):
        return "Seafood"
    if any(word in value for word in ["milk", "cheese", "yogurt", "butter"]):
        return "Dairy"
    if any(word in value for word in ["rice", "bread", "wheat", "pasta", "oat"]):
        return "Grains"
    if any(word in value for word in ["apple", "banana", "orange", "fruit"]):
        return "Fruits"
    if any(word in value for word in ["bean", "lentil", "pea"]):
        return "Legumes"
    if any(word in value for word in ["potato", "tomato", "spinach", "vegetable"]):
        return "Vegetables"
    if any(word in value for word in ["oil", "shortening", "fat"]):
        return "Oils and fats"

    return "Other"


def import_usda_foods():
    download_database()

    with zipfile.ZipFile(ZIP_FILE, "r") as archive:
        food_reader = read_csv_from_zip(archive, "food.csv")
        nutrient_reader = read_csv_from_zip(
            archive, "food_nutrient.csv"
        )

        # USDA nutrient IDs:
        # 1008 = Energy (kcal)
        # 1003 = Protein
        # 1004 = Total lipid (fat)
        # 1005 = Carbohydrate

        nutrients = {}

        print("Reading nutrition values...")

        for row in nutrient_reader:
            try:
                food_id = int(row["fdc_id"])
                nutrient_id = int(row["nutrient_id"])
                amount = float(row["amount"] or 0)
            except (ValueError, TypeError, KeyError):
                continue

            if nutrient_id in [1003, 1004, 1005, 1008]:
                nutrients.setdefault(food_id, {})
                nutrients[food_id][nutrient_id] = amount

        print("Importing food names...")

        added = 0
        skipped = 0

        with app.app_context():
            for row in food_reader:
                try:
                    food_id = int(row["fdc_id"])
                    name = row["description"].strip()
                except (ValueError, TypeError, KeyError):
                    continue

                values = nutrients.get(food_id, {})

                # Only add foods with all four main nutrition values.
                if not all(
                    key in values for key in [1003, 1004, 1005, 1008]
                ):
                    skipped += 1
                    continue

                if not name:
                    continue

                if FoodItem.query.filter_by(name=name).first():
                    skipped += 1
                    continue

                item = FoodItem(
                    name=name,
                    category=category_from_name(name),
                    calories=values[1008],
                    protein=values[1003],
                    fat=values[1004],
                    carbs=values[1005],
                    source="USDA SR Legacy",
                    serving_description="100 g"
                )

                db.session.add(item)
                added += 1

                if added % 500 == 0:
                    db.session.commit()
                    print(f"{added} foods imported...")

            db.session.commit()

            print("USDA import completed.")
            print("New foods added:", added)
            print("Rows skipped:", skipped)
            print("Total catalogue foods:", FoodItem.query.count())

            total = FoodItem.query.count()

            if total < 2500:
                print(
                    "WARNING: The catalogue currently has fewer than "
                    "2500 entries. Check the downloaded CSV files."
                )


def add_indian_examples():
    # Approximate example values per 100 g.
    # Actual nutrition varies by recipe, ingredients and cooking oil.

    indian_foods = [
        ("Plain dosa", "Indian meals", 168, 4.0, 29.0, 3.7),
        ("Masala dosa", "Indian meals", 190, 4.0, 28.0, 7.0),
        ("Idli", "Indian meals", 58, 2.0, 12.0, 0.2),
        ("Plain cooked rice", "Indian meals", 130, 2.7, 28.0, 0.3),
        ("Chicken biryani", "Indian meals", 180, 9.0, 22.0, 6.0),
        ("Egg biryani", "Indian meals", 170, 6.0, 25.0, 5.0),
        ("Mutton biryani", "Indian meals", 200, 10.0, 22.0, 8.0),
        ("Chicken gravy", "Indian meals", 150, 12.0, 5.0, 9.0),
        ("Sambar", "Indian meals", 70, 3.0, 10.0, 2.0),
        ("Rasam", "Indian meals", 35, 1.0, 5.0, 1.0),
        ("Chapati", "Indian meals", 297, 9.0, 50.0, 7.0),
        ("Paneer butter masala", "Indian meals", 220, 9.0, 10.0, 16.0),
        ("Boiled egg (1 large egg - 50 g)", "Eggs", 77.5, 6.5, 0.55, 5.5),
        ("Chicken breast cooked", "Poultry", 165, 31.0, 0.0, 3.6),
        ("Chicken breast raw", "Poultry", 120, 22.5, 0.0, 2.6),
        ("Curd plain", "Dairy", 60, 3.5, 4.7, 3.0),
        ("Banana", "Fruits", 89, 1.1, 22.8, 0.3),
        ("Omelette", "Eggs", 154, 11.0, 1.0, 12.0),
        ("Upma", "Indian meals", 150, 4.0, 24.0, 4.0),
        ("Pongal", "Indian meals", 160, 4.0, 25.0, 5.0)
    ]
    with app.app_context():
        for name, category, calories, protein, carbs, fat in indian_foods:
            existing = FoodItem.query.filter_by(name=name).first()

            if existing:
                continue

            db.session.add(
                FoodItem(
                    name=name,
                    category=category,
                    calories=calories,
                    protein=protein,
                    carbs=carbs,
                    fat=fat,
                    source="Estimated Indian dish example",
                    serving_description="100 g"
                )
            )

        db.session.commit()
        print("Indian example foods added.")
def update_boiled_egg():
    with app.app_context():
        egg = FoodItem.query.filter_by(name="Boiled egg").first()

        if egg:
            egg.name = "Boiled egg (1 large egg - 50 g)"
            egg.calories = 77.5
            egg.protein = 6.5
            egg.carbs = 0.55
            egg.fat = 5.5

            db.session.commit()
            print("Boiled egg updated successfully!")
        else:
            print("Boiled egg was not found.")


if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    import_usda_foods()
    add_indian_examples()
    update_boiled_egg()

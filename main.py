
import json
from datetime import datetime, date, timedelta

from flask import (
    Flask, render_template, request, redirect,
    url_for, session, flash, jsonify
)
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import text, inspect
from sqlalchemy.exc import SQLAlchemyError


# =====================================================
# FLASK CONFIGURATION
# =====================================================

app = Flask(__name__)

app.config["SECRET_KEY"] = "fittrack_secret_key_change_later"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///fittrack.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# =====================================================
# DATABASE MODELS
# =====================================================

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

    phone = db.Column(db.String(20))

    age = db.Column(db.Integer, default=20)
    weight = db.Column(db.Float, default=70)
    height = db.Column(db.Float, default=175)
    goal = db.Column(db.String(100), default="Weight Loss")
    activity = db.Column(db.String(100), default="Moderately Active")


class Food(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))

    food_name = db.Column(db.String(150))
    calories = db.Column(db.Float, default=0)
    protein = db.Column(db.Float, default=0)
    carbs = db.Column(db.Float, default=0)
    fat = db.Column(db.Float, default=0)

    quantity = db.Column(db.Float, default=100)
    meal_type = db.Column(db.String(30), default="Breakfast")
    created_at = db.Column(db.Date, default=date.today)


class FoodItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), unique=True, nullable=False)
    category = db.Column(db.String(80), default="Other")

    calories = db.Column(db.Float, default=0)
    protein = db.Column(db.Float, default=0)
    carbs = db.Column(db.Float, default=0)
    fat = db.Column(db.Float, default=0)

    source = db.Column(db.String(100), default="USDA")
    serving_description = db.Column(db.String(100), default="100 g")


class WeightRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))

    weight = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.now)


# EXERCISE DATABASE
class Exercise(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(150), unique=True, nullable=False)

    muscle_group = db.Column(db.String(50), nullable=False)

    instructions = db.Column(db.Text, default="Perform with controlled movement.")

    equipment = db.Column(db.String(100), default="Bodyweight")

    difficulty = db.Column(db.String(30), default="Beginner")

    met_value = db.Column(db.Float, default=5.0)


# COMPLETED WORKOUTS
class WorkoutRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))

    workout_name = db.Column(db.String(200), nullable=False)

    duration_minutes = db.Column(db.Integer, default=0)

    calories_burned = db.Column(db.Float, default=0)

    created_at = db.Column(db.DateTime, default=datetime.now)

    exercises = db.relationship(
        "WorkoutExercise",
        backref="workout",
        cascade="all, delete-orphan"
    )


# EXERCISES SELECTED FOR A COMPLETED WORKOUT
class WorkoutExercise(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    workout_id = db.Column(
        db.Integer,
        db.ForeignKey("workout_record.id"),
        nullable=False
    )

    exercise_id = db.Column(
        db.Integer,
        db.ForeignKey("exercise.id"),
        nullable=True
    )

    exercise_name = db.Column(db.String(150), nullable=False)

    muscle_group = db.Column(db.String(50))

    sets = db.Column(db.Integer, default=3)

    reps = db.Column(db.Integer, default=12)


# =====================================================
# EXERCISE DATABASE - 10 EXERCISES PER MUSCLE GROUP
# =====================================================

EXERCISE_DATA = {

    "Chest": [
        ("Push-ups", "Bodyweight", "Beginner", 5.0),
        ("Bench Press", "Barbell", "Intermediate", 5.0),
        ("Incline Bench Press", "Barbell", "Intermediate", 5.0),
        ("Decline Bench Press", "Barbell", "Intermediate", 5.0),
        ("Dumbbell Chest Press", "Dumbbells", "Beginner", 5.0),
        ("Incline Dumbbell Press", "Dumbbells", "Intermediate", 5.0),
        ("Chest Fly", "Dumbbells", "Beginner", 4.5),
        ("Cable Crossover", "Cable Machine", "Intermediate", 4.5),
        ("Chest Dips", "Dip Bars", "Advanced", 5.0),
        ("Pec Deck Fly", "Machine", "Beginner", 4.5)
    ],

    "Back": [
        ("Pull-ups", "Pull-up Bar", "Advanced", 5.0),
        ("Lat Pulldown", "Cable Machine", "Beginner", 5.0),
        ("Seated Cable Row", "Cable Machine", "Beginner", 5.0),
        ("Bent Over Barbell Row", "Barbell", "Intermediate", 5.0),
        ("One Arm Dumbbell Row", "Dumbbells", "Beginner", 5.0),
        ("T-Bar Row", "T-Bar", "Intermediate", 5.0),
        ("Deadlift", "Barbell", "Advanced", 6.0),
        ("Straight Arm Pulldown", "Cable Machine", "Beginner", 4.5),
        ("Chest Supported Row", "Machine", "Beginner", 4.5),
        ("Inverted Row", "Bodyweight", "Intermediate", 5.0)
    ],

    "Shoulders": [
        ("Shoulder Press", "Dumbbells", "Beginner", 4.5),
        ("Military Press", "Barbell", "Intermediate", 5.0),
        ("Arnold Press", "Dumbbells", "Intermediate", 4.5),
        ("Lateral Raises", "Dumbbells", "Beginner", 4.0),
        ("Front Raises", "Dumbbells", "Beginner", 4.0),
        ("Reverse Fly", "Dumbbells", "Beginner", 4.0),
        ("Face Pulls", "Cable Machine", "Beginner", 4.0),
        ("Upright Row", "Barbell", "Intermediate", 4.5),
        ("Cable Lateral Raise", "Cable Machine", "Intermediate", 4.0),
        ("Rear Delt Machine Fly", "Machine", "Beginner", 4.0)
    ],

    "Biceps": [
        ("Dumbbell Curls", "Dumbbells", "Beginner", 3.5),
        ("Barbell Curls", "Barbell", "Beginner", 3.5),
        ("Hammer Curls", "Dumbbells", "Beginner", 3.5),
        ("Preacher Curls", "Machine", "Beginner", 3.5),
        ("Concentration Curls", "Dumbbells", "Beginner", 3.5),
        ("Cable Biceps Curl", "Cable Machine", "Beginner", 3.5),
        ("Incline Dumbbell Curl", "Dumbbells", "Intermediate", 3.5),
        ("Reverse Barbell Curl", "Barbell", "Intermediate", 3.5),
        ("Spider Curls", "Dumbbells", "Intermediate", 3.5),
        ("EZ Bar Curl", "EZ Bar", "Beginner", 3.5)
    ],

    "Triceps": [
        ("Triceps Pushdown", "Cable Machine", "Beginner", 3.5),
        ("Overhead Triceps Extension", "Dumbbells", "Beginner", 3.5),
        ("Skull Crushers", "EZ Bar", "Intermediate", 3.5),
        ("Close Grip Bench Press", "Barbell", "Intermediate", 4.0),
        ("Diamond Push-ups", "Bodyweight", "Intermediate", 4.0),
        ("Bench Dips", "Bench", "Beginner", 3.5),
        ("Rope Pushdown", "Cable Machine", "Beginner", 3.5),
        ("Single Arm Pushdown", "Cable Machine", "Beginner", 3.5),
        ("Dumbbell Kickbacks", "Dumbbells", "Beginner", 3.5),
        ("Overhead Cable Extension", "Cable Machine", "Intermediate", 3.5)
    ],

    "Legs": [
        ("Squats", "Bodyweight", "Beginner", 6.0),
        ("Barbell Squats", "Barbell", "Advanced", 6.0),
        ("Lunges", "Bodyweight", "Beginner", 5.0),
        ("Leg Press", "Machine", "Beginner", 5.0),
        ("Leg Extension", "Machine", "Beginner", 4.5),
        ("Leg Curl", "Machine", "Beginner", 4.5),
        ("Romanian Deadlift", "Barbell", "Intermediate", 5.5),
        ("Bulgarian Split Squat", "Dumbbells", "Advanced", 5.5),
        ("Goblet Squat", "Dumbbell", "Beginner", 5.0),
        ("Step-ups", "Bench", "Beginner", 5.0)
    ],

    "Abs": [
        ("Plank", "Bodyweight", "Beginner", 3.8),
        ("Crunches", "Bodyweight", "Beginner", 3.8),
        ("Reverse Crunches", "Bodyweight", "Beginner", 3.8),
        ("Leg Raises", "Bodyweight", "Intermediate", 4.0),
        ("Bicycle Crunches", "Bodyweight", "Beginner", 4.0),
        ("Russian Twists", "Bodyweight", "Beginner", 4.0),
        ("Mountain Climbers", "Bodyweight", "Intermediate", 5.0),
        ("Cable Crunches", "Cable Machine", "Intermediate", 4.0),
        ("Ab Wheel Rollout", "Ab Wheel", "Advanced", 4.5),
        ("Dead Bug", "Bodyweight", "Beginner", 3.5)
    ],

    "Calves": [
        ("Standing Calf Raises", "Machine", "Beginner", 4.0),
        ("Seated Calf Raises", "Machine", "Beginner", 4.0),
        ("Single Leg Calf Raises", "Bodyweight", "Beginner", 4.0),
        ("Donkey Calf Raises", "Machine", "Intermediate", 4.0),
        ("Leg Press Calf Raises", "Machine", "Beginner", 4.0),
        ("Smith Machine Calf Raises", "Smith Machine", "Intermediate", 4.0),
        ("Dumbbell Calf Raises", "Dumbbells", "Beginner", 4.0),
        ("Jump Rope", "Jump Rope", "Intermediate", 8.0),
        ("Box Jumps", "Box", "Advanced", 8.0),
        ("Farmer Walk on Toes", "Dumbbells", "Intermediate", 5.0)
    ]

}


# =====================================================
# DATABASE SETUP AND SAFE MIGRATIONS
# =====================================================

with app.app_context():

    db.create_all()

    # Preserve existing user and food data.
    inspector = inspect(db.engine)

    user_columns = [
        column["name"]
        for column in inspector.get_columns("user")
    ]

    if "phone" not in user_columns:
        db.session.execute(
            text("ALTER TABLE user ADD COLUMN phone VARCHAR(20)")
        )

    food_columns = [
        column["name"]
        for column in inspect(db.engine).get_columns("food")
    ]

    food_migrations = {
        "carbs": "FLOAT DEFAULT 0",
        "fat": "FLOAT DEFAULT 0",
        "quantity": "FLOAT DEFAULT 100",
        "meal_type": "VARCHAR(30) DEFAULT 'Breakfast'"
    }

    for column_name, column_type in food_migrations.items():

        if column_name not in food_columns:

            db.session.execute(
                text(
                    f"ALTER TABLE food ADD COLUMN "
                    f"{column_name} {column_type}"
                )
            )

    db.session.commit()

    # Add missing exercises without deleting existing records.
    for muscle_group, exercise_list in EXERCISE_DATA.items():

        for name, equipment, difficulty, met_value in exercise_list:

            existing = Exercise.query.filter_by(name=name).first()

            if not existing:

                exercise = Exercise(
                    name=name,
                    muscle_group=muscle_group,
                    instructions=(
                        f"Perform {name} with controlled movement "
                        "and correct technique."
                    ),
                    equipment=equipment,
                    difficulty=difficulty,
                    met_value=met_value
                )

                db.session.add(exercise)

    db.session.commit()


# =====================================================
# LOGIN HELPERS
# =====================================================

def login_required():
    return "user_id" in session


def get_current_user():

    if not login_required():
        return None

    return db.session.get(User, session["user_id"])


# =====================================================
# HOME
# =====================================================

@app.route("/")
def home():

    if login_required():
        return redirect(url_for("dashboard"))

    return redirect(url_for("login"))


# =====================================================
# LOGIN
# =====================================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):

            session.clear()
            session["user_id"] = user.id

            return redirect(url_for("dashboard"))

        flash("Invalid email or password.")

    return render_template("login.html")


# =====================================================
# SIGNUP
# =====================================================

@app.route("/signup", methods=["GET", "POST"])
def signup():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not name or not email or not password:

            flash("Please fill in all required fields.")
            return redirect(url_for("signup"))

        if confirm_password and password != confirm_password:

            flash("Passwords do not match.")
            return redirect(url_for("signup"))

        if User.query.filter_by(email=email).first():

            flash("Email already registered.")
            return redirect(url_for("signup"))

        user = User(
            name=name,
            email=email,
            phone=phone,
            password=generate_password_hash(password)
        )

        try:

            db.session.add(user)
            db.session.commit()

            session["user_id"] = user.id

            return redirect(url_for("onboarding"))

        except SQLAlchemyError:

            db.session.rollback()
            flash("Could not create your account.")

    return render_template("signup.html")


# =====================================================
# ONBOARDING
# =====================================================

@app.route("/onboarding", methods=["GET", "POST"])
def onboarding():

    user = get_current_user()

    if not user:
        return redirect(url_for("login"))

    if request.method == "POST":

        try:

            user.age = int(request.form["age"])
            user.weight = float(request.form["weight"])
            user.height = float(request.form["height"])
            user.goal = request.form["goal"]
            user.activity = request.form["activity"]

            if user.age <= 0 or user.weight <= 0 or user.height <= 0:
                raise ValueError

            db.session.add(
                WeightRecord(
                    user_id=user.id,
                    weight=user.weight
                )
            )

            db.session.commit()

            return redirect(url_for("dashboard"))

        except (ValueError, KeyError):

            db.session.rollback()
            flash("Please enter valid onboarding details.")

    return render_template("onboarding.html", user=user)


# =====================================================
# DASHBOARD
# =====================================================

@app.route("/dashboard")
def dashboard():

    user = get_current_user()

    if not user:
        return redirect(url_for("login"))

    today = date.today()

    foods = Food.query.filter_by(
        user_id=user.id,
        created_at=today
    ).order_by(Food.id.desc()).all()

    total_calories = sum(food.calories or 0 for food in foods)
    total_protein = sum(food.protein or 0 for food in foods)
    total_carbs = sum(food.carbs or 0 for food in foods)
    total_fat = sum(food.fat or 0 for food in foods)

    calorie_goal = 2000

    calorie_percentage = (
        round(total_calories / calorie_goal * 100)
        if calorie_goal else 0
    )

    calorie_percentage = min(calorie_percentage, 100)

    today_start = datetime.combine(today, datetime.min.time())
    tomorrow_start = today_start + timedelta(days=1)

    today_workouts = WorkoutRecord.query.filter(
        WorkoutRecord.user_id == user.id,
        WorkoutRecord.created_at >= today_start,
        WorkoutRecord.created_at < tomorrow_start
    ).order_by(WorkoutRecord.created_at.desc()).all()

    workout_minutes = sum(
        item.duration_minutes or 0 for item in today_workouts
    )

    calories_burned = sum(
        item.calories_burned or 0 for item in today_workouts
    )

    return render_template(
        "dashboard.html",
        user=user,
        today=today,
        foods=foods,

        total_calories=round(total_calories, 1),
        total_protein=round(total_protein, 1),
        total_carbs=round(total_carbs, 1),
        total_fat=round(total_fat, 1),

        calories=round(total_calories, 1),
        protein=round(total_protein, 1),

        calorie_goal=calorie_goal,
        calorie_percentage=calorie_percentage,

        calories_burned=round(calories_burned, 1),
        workout_minutes=workout_minutes,
        workout_time=workout_minutes,

        workouts=today_workouts,
        recent_workouts=today_workouts
    )


# =====================================================
# WORKOUT PLANNER AND AUTOMATIC CALORIE CALCULATION
# =====================================================

@app.route("/workout", methods=["GET", "POST"])
def workout():

    user = get_current_user()

    if not user:
        return redirect(url_for("login"))

    if request.method == "POST":

        try:

            workout_name = request.form.get(
                "workout_name", ""
            ).strip()

            # Your workout.html uses name="duration".
            duration = int(request.form.get("duration", 0))

            if not workout_name:
                raise ValueError("Workout name is required.")

            if duration <= 0 or duration > 600:
                raise ValueError("Invalid workout duration.")

            # Read selected exercise information.
            selected_data = json.loads(
                request.form.get("selected_exercises", "[]")
            )

            if not isinstance(selected_data, list):
                raise ValueError("Invalid exercise selection.")

            # Find selected exercises in the database.
            selected_records = []
            seen_names = set()

            for item in selected_data:

                if not isinstance(item, dict):
                    continue

                name = str(item.get("name", "")).strip()

                if not name or name in seen_names:
                    continue

                exercise = Exercise.query.filter_by(name=name).first()

                if not exercise:
                    continue

                sets = int(item.get("sets", 3))
                reps = int(item.get("reps", 12))

                if not 1 <= sets <= 20:
                    raise ValueError("Invalid number of sets.")

                if not 1 <= reps <= 100:
                    raise ValueError("Invalid number of reps.")

                selected_records.append({
                    "exercise": exercise,
                    "sets": sets,
                    "reps": reps
                })

                seen_names.add(name)

            # Calculate average MET from selected exercises.
            if selected_records:

                average_met = sum(
                    item["exercise"].met_value
                    for item in selected_records
                ) / len(selected_records)

            else:

                # General moderate workout estimate.
                average_met = 5.0

            # Get body weight from user profile.
            body_weight = float(user.weight or 70)

            if body_weight <= 0:
                body_weight = 70

            # MET calorie formula:
            # Calories = MET x 3.5 x weight / 200 x minutes
            calories = (
                average_met * 3.5 * body_weight / 200
            ) * duration

            calories = round(calories, 1)

            # Save completed workout.
            record = WorkoutRecord(
                user_id=user.id,
                workout_name=workout_name,
                duration_minutes=duration,
                calories_burned=calories
            )

            db.session.add(record)
            db.session.flush()

            # Save each selected exercise and its sets/reps.
            for item in selected_records:

                exercise_record = WorkoutExercise(
                    workout_id=record.id,
                    exercise_id=item["exercise"].id,
                    exercise_name=item["exercise"].name,
                    muscle_group=item["exercise"].muscle_group,
                    sets=item["sets"],
                    reps=item["reps"]
                )

                db.session.add(exercise_record)

            db.session.commit()

            flash(
                f"Workout saved! Estimated calories burned: "
                f"{calories} kcal"
            )

            return redirect(url_for("workout"))

        except (ValueError, TypeError, KeyError, json.JSONDecodeError):

            db.session.rollback()
            flash("Please enter valid workout details.")

        except SQLAlchemyError:

            db.session.rollback()
            flash("Could not save workout. Please try again.")

    today = date.today()

    today_start = datetime.combine(today, datetime.min.time())
    tomorrow_start = today_start + timedelta(days=1)

    workouts = WorkoutRecord.query.filter(
        WorkoutRecord.user_id == user.id
    ).order_by(
        WorkoutRecord.created_at.desc()
    ).limit(30).all()

    today_workouts = WorkoutRecord.query.filter(
        WorkoutRecord.user_id == user.id,
        WorkoutRecord.created_at >= today_start,
        WorkoutRecord.created_at < tomorrow_start
    ).all()

    workout_minutes = sum(
        item.duration_minutes or 0 for item in today_workouts
    )

    calories_burned = sum(
        item.calories_burned or 0 for item in today_workouts
    )

    exercises = Exercise.query.order_by(
        Exercise.muscle_group,
        Exercise.name
    ).all()

    return render_template(
        "workout.html",
        user=user,
        exercises=exercises,
        workouts=workouts,
        workout_minutes=workout_minutes,
        calories_burned=round(calories_burned, 1)
    )


# =====================================================
# EXERCISE DATABASE API
# =====================================================

@app.route("/search_exercises")
def search_exercises():

    if not login_required():
        return jsonify([]), 401

    query = request.args.get("q", "").strip()

    results = Exercise.query.filter(
        Exercise.name.ilike(f"%{query}%")
    ).order_by(Exercise.name).limit(50).all()

    return jsonify([
        {
            "id": item.id,
            "name": item.name,
            "muscle_group": item.muscle_group,
            "equipment": item.equipment,
            "difficulty": item.difficulty,
            "instructions": item.instructions
        }
        for item in results
    ])


# =====================================================
# FOOD SEARCH API
# =====================================================

@app.route("/search_foods")
def search_foods():

    if not login_required():
        return jsonify([]), 401

    query = request.args.get("q", "").strip()

    if len(query) < 2:
        return jsonify([])

    results = FoodItem.query.filter(
        FoodItem.name.ilike(f"%{query}%")
    ).order_by(FoodItem.name).limit(30).all()

    return jsonify([
        {
            "id": item.id,
            "name": item.name,
            "category": item.category,
            "calories": round(item.calories or 0, 1),
            "protein": round(item.protein or 0, 1),
            "carbs": round(item.carbs or 0, 1),
            "fat": round(item.fat or 0, 1),
            "serving": item.serving_description
        }
        for item in results
    ])


# =====================================================
# DIET TRACKER
# =====================================================

@app.route("/diet", methods=["GET", "POST"])
def diet():

    user = get_current_user()

    if not user:
        return redirect(url_for("login"))

    today = date.today()

    if request.method == "POST":

        try:

            food_item_id = int(request.form["food_item_id"])
            quantity = float(request.form["quantity"])

            meal_type = request.form.get(
                "meal_type", "Breakfast"
            )

            item = db.session.get(FoodItem, food_item_id)

            if not item:

                flash("Please select a valid food.")
                return redirect(url_for("diet"))

            if quantity <= 0 or quantity > 5000:

                flash("Enter a quantity between 1 and 5000 grams.")
                return redirect(url_for("diet"))

            if meal_type not in [
                "Breakfast", "Lunch", "Dinner", "Snacks"
            ]:

                flash("Please select a valid meal.")
                return redirect(url_for("diet"))

            # Food values are stored per 100 grams.
            multiplier = quantity / 100

            food = Food(
                user_id=user.id,
                food_name=item.name,
                calories=(item.calories or 0) * multiplier,
                protein=(item.protein or 0) * multiplier,
                carbs=(item.carbs or 0) * multiplier,
                fat=(item.fat or 0) * multiplier,
                quantity=quantity,
                meal_type=meal_type,
                created_at=today
            )

            db.session.add(food)
            db.session.commit()

            flash("Food added successfully!")

        except (ValueError, TypeError, KeyError):

            db.session.rollback()
            flash("Please enter valid food and quantity details.")

        except SQLAlchemyError:

            db.session.rollback()
            flash("Database error. Food could not be saved.")

        return redirect(url_for("diet"))

    foods = Food.query.filter_by(
        user_id=user.id,
        created_at=today
    ).order_by(Food.id.desc()).all()

    total_calories = sum(food.calories or 0 for food in foods)
    total_protein = sum(food.protein or 0 for food in foods)
    total_carbs = sum(food.carbs or 0 for food in foods)
    total_fat = sum(food.fat or 0 for food in foods)

    meal_groups = {
        meal: [
            food for food in foods
            if food.meal_type == meal
        ]
        for meal in ["Breakfast", "Lunch", "Dinner", "Snacks"]
    }

    return render_template(
        "diet.html",
        user=user,
        foods=foods,
        meal_groups=meal_groups,
        total_calories=round(total_calories, 1),
        total_protein=round(total_protein, 1),
        total_carbs=round(total_carbs, 1),
        total_fat=round(total_fat, 1)
    )


# =====================================================
# DELETE FOOD
# =====================================================

@app.route("/delete_food/<int:id>", methods=["POST"])
def delete_food(id):

    user = get_current_user()

    if not user:
        return redirect(url_for("login"))

    food = db.session.get(Food, id)

    if food and food.user_id == user.id:

        db.session.delete(food)
        db.session.commit()

        flash("Food entry deleted.")

    return redirect(url_for("diet"))


# =====================================================
# PROGRESS
# =====================================================

@app.route("/progress", methods=["GET", "POST"])
def progress():

    user = get_current_user()

    if not user:
        return redirect(url_for("login"))

    if request.method == "POST":

        try:

            new_weight = float(request.form["weight"])

            if new_weight <= 0 or new_weight > 500:
                raise ValueError

            user.weight = new_weight

            db.session.add(
                WeightRecord(
                    user_id=user.id,
                    weight=new_weight
                )
            )

            db.session.commit()

            flash("Weight updated successfully!")

            return redirect(url_for("progress"))

        except (ValueError, KeyError):

            db.session.rollback()
            flash("Please enter a valid weight.")

    records = WeightRecord.query.filter_by(
        user_id=user.id
    ).order_by(WeightRecord.created_at.asc()).all()

    starting_weight = records[0].weight if records else user.weight
    current_weight = user.weight or starting_weight or 0

    weight_change = round(
        current_weight - starting_weight, 1
    ) if starting_weight else 0

    return render_template(
        "progress.html",
        user=user,
        records=records,
        current_weight=current_weight,
        starting_weight=starting_weight,
        weight_change=weight_change
    )


# =====================================================
# FITNESS DETAILS
# =====================================================

@app.route("/details")
def details():

    user = get_current_user()

    if not user:
        return redirect(url_for("login"))

    return render_template("details.html", user=user)


# =====================================================
# PROFILE
# =====================================================

@app.route("/profile", methods=["GET", "POST"])
def profile():

    user = get_current_user()

    if not user:
        return redirect(url_for("login"))

    if request.method == "POST":

        try:

            name = request.form.get("name", "").strip()
            phone = request.form.get("phone", "").strip()

            age = int(request.form["age"])
            height = float(request.form["height"])
            weight = float(request.form.get("weight", user.weight or 70))

            goal = request.form.get("goal", user.goal)
            activity = request.form.get("activity", user.activity)

            if not name or age <= 0 or height <= 0 or weight <= 0:
                raise ValueError

            user.name = name
            user.phone = phone
            user.age = age
            user.height = height
            user.weight = weight
            user.goal = goal
            user.activity = activity

            db.session.commit()

            flash("Profile updated successfully!")

            return redirect(url_for("profile"))

        except (ValueError, KeyError):

            db.session.rollback()
            flash("Please enter valid profile details.")

        except SQLAlchemyError:

            db.session.rollback()
            flash("Could not update your profile.")

    return render_template("profile.html", user=user)


# =====================================================
# LOGOUT
# =====================================================

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))


# =====================================================
# RUN APPLICATION
# =====================================================

if __name__ == "__main__":
    app.run(debug=True)

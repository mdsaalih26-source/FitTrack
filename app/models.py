
from datetime import date, datetime
from .database import db


# USER TABLE
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

    age = db.Column(db.Integer)
    weight = db.Column(db.Float)
    height = db.Column(db.Float)

    goal = db.Column(db.String(100))
    activity = db.Column(db.String(100))


# FOOD DIARY TABLE
class Food(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    food_name = db.Column(db.String(200), nullable=False)

    calories = db.Column(db.Integer, default=0)
    protein = db.Column(db.Float, default=0)
    carbs = db.Column(db.Float, default=0)
    fat = db.Column(db.Float, default=0)

    quantity = db.Column(db.Float, default=100)
    meal_type = db.Column(db.String(50), default="Breakfast")

    created_at = db.Column(db.Date, default=date.today)


# FOOD DATABASE TABLE
class FoodItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(200), unique=True, nullable=False)
    category = db.Column(db.String(100))

    calories = db.Column(db.Float, default=0)
    protein = db.Column(db.Float, default=0)
    carbs = db.Column(db.Float, default=0)
    fat = db.Column(db.Float, default=0)

    source = db.Column(db.String(200))
    serving_description = db.Column(
        db.String(100),
        default="100 g"
    )


# WEIGHT PROGRESS TABLE
class WeightRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    weight = db.Column(db.Float, nullable=False)

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

class WorkoutRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    exercise_name = db.Column(db.String(150), nullable=False)
    muscle_group = db.Column(db.String(100))
    sets = db.Column(db.Integer, default=0)
    reps = db.Column(db.Integer, default=0)
    calories_burned = db.Column(db.Float, default=0)
    duration_minutes = db.Column(db.Integer, default=0)

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

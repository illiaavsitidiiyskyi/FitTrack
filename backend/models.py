import hashlib
import os
from peewee import *
from datetime import datetime

db = SqliteDatabase(None)


class BaseModel(Model):
    class Meta:
        database = db


# ──────────────────────────────────────────────
# Users
# ──────────────────────────────────────────────
class User(BaseModel):
    username       = CharField(unique=True, max_length=50)
    email          = CharField(unique=True, max_length=120)
    password_hash  = CharField(max_length=128)
    salt           = CharField(max_length=32)
    created_at     = DateTimeField(default=datetime.utcnow)
    height_cm      = FloatField(null=True)
    weight_kg      = FloatField(null=True)
    goal           = CharField(max_length=50, default="general_fitness")

    class Meta:
        table_name = "users"

    @staticmethod
    def _hash(password: str, salt: str) -> str:
        return hashlib.sha256((salt + password).encode()).hexdigest()

    def set_password(self, password: str):
        self.salt          = os.urandom(16).hex()
        self.password_hash = self._hash(password, self.salt)

    def check_password(self, password: str) -> bool:
        return self.password_hash == self._hash(password, self.salt)


# ──────────────────────────────────────────────
# Workout journal
# ──────────────────────────────────────────────
class Exercise(BaseModel):
    name         = CharField(max_length=100)
    category     = CharField(max_length=50)
    muscle_group = CharField(max_length=100)
    equipment    = CharField(max_length=50, default="barbell")
    description  = TextField(default="")

    class Meta:
        table_name = "exercises"


class Workout(BaseModel):
    user       = ForeignKeyField(User, backref="workouts", on_delete="CASCADE")
    name       = CharField(max_length=100, default="Workout")
    date       = DateField(default=datetime.utcnow)
    duration   = IntegerField(default=0)
    notes      = TextField(default="")
    created_at = DateTimeField(default=datetime.utcnow)

    class Meta:
        table_name = "workouts"


class WorkoutSet(BaseModel):
    workout    = ForeignKeyField(Workout, backref="sets", on_delete="CASCADE")
    exercise   = ForeignKeyField(Exercise, backref="sets")
    set_number = IntegerField(default=1)
    reps       = IntegerField(null=True)
    weight_kg  = FloatField(null=True)
    duration   = IntegerField(null=True)
    notes      = TextField(default="")

    class Meta:
        table_name = "workout_sets"


# ──────────────────────────────────────────────
# Nutrition
# ──────────────────────────────────────────────
class Food(BaseModel):
    name             = CharField(max_length=100)
    calories_per_100 = FloatField()
    protein_per_100  = FloatField(default=0)
    carbs_per_100    = FloatField(default=0)
    fat_per_100      = FloatField(default=0)
    is_custom        = BooleanField(default=False)
    created_by       = ForeignKeyField(User, null=True, backref="custom_foods")

    class Meta:
        table_name = "foods"


class FoodLog(BaseModel):
    user      = ForeignKeyField(User, backref="food_logs", on_delete="CASCADE")
    food      = ForeignKeyField(Food, backref="logs")
    date      = DateField(default=datetime.utcnow)
    meal_type = CharField(max_length=20, default="snack")
    grams     = FloatField()

    @property
    def calories(self):
        return round(self.food.calories_per_100 * self.grams / 100, 1)

    class Meta:
        table_name = "food_logs"


# ──────────────────────────────────────────────
# Training programs
# ──────────────────────────────────────────────
class TrainingProgram(BaseModel):
    name           = CharField(max_length=100)
    description    = TextField(default="")
    difficulty     = CharField(max_length=20, default="intermediate")
    duration_weeks = IntegerField(default=4)
    days_per_week  = IntegerField(default=3)
    goal           = CharField(max_length=50, default="general_fitness")

    class Meta:
        table_name = "training_programs"


class ProgramDay(BaseModel):
    program    = ForeignKeyField(TrainingProgram, backref="days", on_delete="CASCADE")
    day_number = IntegerField()
    name       = CharField(max_length=100, default="")
    notes      = TextField(default="")

    class Meta:
        table_name = "program_days"


class ProgramExercise(BaseModel):
    day      = ForeignKeyField(ProgramDay, backref="exercises", on_delete="CASCADE")
    exercise = ForeignKeyField(Exercise, backref="program_exercises")
    sets     = IntegerField(default=3)
    reps     = CharField(max_length=20, default="8-12")
    rest_sec = IntegerField(default=90)
    order    = IntegerField(default=0)

    class Meta:
        table_name = "program_exercises"


class UserProgram(BaseModel):
    user       = ForeignKeyField(User, backref="programs", on_delete="CASCADE")
    program    = ForeignKeyField(TrainingProgram, backref="user_programs")
    started_at = DateField(default=datetime.utcnow)
    is_active  = BooleanField(default=True)

    class Meta:
        table_name = "user_programs"


# ──────────────────────────────────────────────
# Achievements & personal records
# ──────────────────────────────────────────────
class Achievement(BaseModel):
    key         = CharField(unique=True, max_length=50)
    name        = CharField(max_length=100)
    description = TextField(default="")
    icon        = CharField(max_length=10, default="🏆")

    class Meta:
        table_name = "achievements"


class UserAchievement(BaseModel):
    user        = ForeignKeyField(User, backref="achievements", on_delete="CASCADE")
    achievement = ForeignKeyField(Achievement, backref="users")
    earned_at   = DateTimeField(default=datetime.utcnow)

    class Meta:
        table_name  = "user_achievements"
        indexes     = ((("user", "achievement"), True),)


class PersonalRecord(BaseModel):
    user        = ForeignKeyField(User, backref="records", on_delete="CASCADE")
    exercise    = ForeignKeyField(Exercise, backref="records")
    weight_kg   = FloatField(null=True)
    reps        = IntegerField(null=True)
    set_ref     = ForeignKeyField(WorkoutSet, null=True)
    achieved_at = DateField(default=datetime.utcnow)

    class Meta:
        table_name = "personal_records"


TABLES = [
    User, Exercise, Workout, WorkoutSet,
    Food, FoodLog,
    TrainingProgram, ProgramDay, ProgramExercise, UserProgram,
    Achievement, UserAchievement, PersonalRecord,
]
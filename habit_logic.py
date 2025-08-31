from models import Habit

def get_todays_habits():
    return Habit.query.all()

from flask_sqlalchemy import SQLAlchemy
from datetime import date
import json

db = SQLAlchemy()

class Habit(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    habit_type = db.Column(db.String(10), nullable=False)
    description = db.Column(db.Text, default='')
    reps = db.Column(db.Integer, nullable=True, default=None)

    days_json = db.Column(db.Text, nullable=False, default=json.dumps([0,0,0,0,0,0,0]))

    @property
    def days(self):
        return json.loads(self.days_json)

    @days.setter
    def days(self, value):
        self.days_json = json.dumps(value)



class Completion(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    habit_id = db.Column(db.Integer, db.ForeignKey('habit.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    reps = db.Column(db.Integer, nullable=True)

    habit = db.relationship('Habit', backref=db.backref('completions', lazy=True))

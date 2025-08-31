
from flask import Flask, render_template, redirect, url_for, request, jsonify
from models import db, Habit, Completion
from habit_logic import get_todays_habits
from datetime import date
from flask_migrate import Migrate


app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///habit_planner.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = 'replace-with-a-secure-key'

migrate = Migrate(app, db)

db.init_app(app)


@app.route('/')
def home():
    return redirect(url_for('habit_view'))

@app.route('/habits')
def habit_view():
    habits = Habit.query.all()
    today = date.today()
    completed_today = {c.habit_id for c in Completion.query.filter_by(date=today).all()}
    return render_template('habit_view.html', habits=habits, completed_today=completed_today)




@app.route('/habits/create', methods=['GET', 'POST'])
def create_habit():
    if request.method == 'POST':
        name = request.form['name']
        habit_type = request.form['habit_type']
        description = request.form.get('description', '')

        days_selected = request.form.getlist('days')
        days = [0]*7
        for d in days_selected:
            days[int(d)] = 1

        reps_raw = request.form.get('reps', '').strip()
        try:
            reps = int(reps_raw) if reps_raw != '' else None
        except ValueError:
            reps = None


        new_habit = Habit(name=name, habit_type=habit_type, description=description, reps=reps, days=days)
        db.session.add(new_habit)
        db.session.commit()
        return redirect(url_for('habit_view'))
    return render_template('create_edit_habit.html', habit=None)


@app.route('/habits/edit/<int:habit_id>', methods=['GET', 'POST'])
def edit_habit(habit_id):
    habit = Habit.query.get_or_404(habit_id)
    if request.method == 'POST':
        habit.name = request.form['name']
        habit.habit_type = request.form['habit_type']
        habit.description = request.form.get('description', '')

        days_selected = request.form.getlist('days')
        days = [0]*7
        for d in days_selected:
            days[int(d)] = 1
        habit.days = days

        reps_raw = request.form.get('reps', '').strip()
        try:
            habit.reps = int(reps_raw) if reps_raw != '' else None
        except ValueError:
            habit.reps = None
        


        db.session.commit()
        return redirect(url_for('habit_view'))
    return render_template('create_edit_habit.html', habit=habit)


@app.route('/habits/delete/<int:habit_id>', methods=['POST'])
def delete_habit(habit_id):
    habit = Habit.query.get_or_404(habit_id)
    Completion.query.filter_by(habit_id=habit.id).delete()
    db.session.delete(habit)
    db.session.commit()
    return redirect(url_for('habit_view'))

@app.route('/calendar/', defaults={'view_type': 'daily'})
@app.route('/calendar/<view_type>')
def calendar_view(view_type='daily'):
    habits = Habit.query.all()
    today = date.today()
    weekday = today.weekday()

    # habits that are active today
    todays_habits = [h for h in habits if h.days[weekday] == 1]

    week_habits = {i: [] for i in range(7)}
    for habit in habits:
        for i, active in enumerate(habit.days):
            if active == 1:
                week_habits[i].append(habit)

    # set of habit ids completed today
    completed_today = {c.habit_id for c in Completion.query.filter_by(date=today).all()}

    # allow page rotations for timeframes
    views = ['daily', 'weekly', 'monthly', 'yearly']
    if view_type not in views:
        view_type = 'daily'
    index = views.index(view_type)
    prev_view = views[index - 1] if index > 0 else views[-1]
    next_view = views[index + 1] if index < len(views) - 1 else views[0]

    return render_template('calendar_view.html', weekday=weekday, week_habits=week_habits, habits=todays_habits, completed_today=completed_today, view_type=view_type, next_view=next_view, prev_view=prev_view)




# toggle endpoint used by JS fetch
@app.route('/habit/<int:habit_id>/toggle_complete', methods=['POST'])
def toggle_complete(habit_id):
    habit = Habit.query.get_or_404(habit_id)
    reps = habit.reps if habit.reps is not None else None
    today = date.today()
    completion = Completion.query.filter_by(habit_id=habit_id, date=today).first()
    if completion:
        db.session.delete(completion)
        db.session.commit()
        return jsonify({'done': False})
    else:
        new_completion = Completion(habit_id=habit_id, date=today, reps=reps)
        db.session.add(new_completion)
        db.session.commit()
        return jsonify({'done': True})


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)

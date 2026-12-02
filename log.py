#this blueprint is for the views: Log Workout, Log Routine, Progress

from flask import (
    Blueprint, flash, g, redirect, render_template, request, url_for
)

from .db import get_db
#decimal import for weight value in WorkoutExercise
#from decimal import Decimal  #this import is no longer needed
#datetime import for the date value in Goal
from datetime import date

bp = Blueprint('log', __name__)

#define code here

@bp.route('/log_workout', methods=['GET', 'POST'])
def log_workout():
    if request.method == 'POST':
        db = get_db() #connection to database
        #insert into the table using parameterized query
        db.execute(
            "INSERT INTO WorkoutExercise (workoutId, exerciseId, sets, reps, weight) VALUES (?, ?, ?, ?, ?)",
            (request.form['workoutId'], request.form['exerciseId'], request.form['sets'], request.form['reps'], request.form['weight'])
        )
        db.commit() #commit changes
        flash('Workout Log Successful!')
        return redirect(url_for('log.log_workout'))
    return render_template('log/log_workout.html')

@bp.route('/log_routine', methods=['GET', 'POST'])
def log_routine():
    if request.method == 'POST':
        db = get_db() #connection to database
        #insert into the table using parameterized query
        #adjusted so that user only has to input Name, Target Area, and Details
        db.execute(
            "INSERT INTO Routine (userId, name, targetArea, details) VALUES (?, ?, ?, ?)",
            (g.user['userId'], request.form['name'], request.form['targetArea'], request.form['details'])
        )
        db.commit() #commit changes
        flash('Routine Successfully Saved!')
        return redirect(url_for('log.log_routine'))
    return render_template('log/log_routine.html')

@bp.route('/progress', methods=['GET', 'POST'])
def progress():
    db = get_db() #connection to database
    if request.method == 'POST':
        target_date = date.fromisoformat(request.form['targetDate'])
        #insert into the table using parameterized query
        #adjusted so that user only has to input Goal descr. and Target date
        db.execute(
            "INSERT INTO Goal(userId, description, targetDate)VALUES (?, ?, ?)",
            (g.user['userId'], request.form['description'], target_date)
        )
        db.commit() # commit changes
        flash('Goal Added Successfully!')
        return redirect(url_for('log.progress'))
    #allos goals to be marked as commpleted
    goals = db.execute(
        "SELECT * FROM Goal WHERE userId = ?",
        (g.user['userId'],)
    ).fetchall()
    return render_template('log/progress.html', goals=goals)

#Method to update the "Completed" column of the Goal table
@bp.route('/<int:goalId>/complete', methods=['POST'])
def complete_goal(goalId):
    db = get_db() #connection to database
    #update the table
    db.execute(
        "UPDATE Goal SET completed = 1 WHERE goalId = ? AND userId = ?", (goalId, g.user['userId'])
    )
    db.commit() #commit changes
    flash('Goal Marked as Complete!')
    return redirect(url_for('log.progress'))

"""
obsolete code

#connection to database
conn = sqlite3.connect("create_tables.sql")
cursor = conn.cursor()

#Log Workout User Input
workoutId int(input("Enter the workout ID:"))
exerciseId int(input("Enter the exercise ID:"))
sets int(input("Enter the number of sets you completed:"))
reps int(input("Enter the number of reps you completed:"))
weight Decimal(input("Enter the weight you used for this workout:"))

#Insert into the table using parameterized query
sql = "INSERT INTO WorkoutExercise (workoutId, exerciseId, sets, reps, weight) VALUES (?, ?, ?, ?, ?)"
cursor.execute(sql, (workoutId, exerciseId, sets, reps, weight))

#Commit Changes
conn.commit()

#Verify
cursor.execute("SELECT * FROM WorkoutExercise")
for row in cursor.fetchall():
    print(row)

#Log Routine User Input
routineId int(input("Enter the routine ID:"))
userId int(input("Enter your user ID:"))
name input("Enter your name:")
targetArea input("Enter your target:")
details input("Enter the details of your routine:")

#Insert into the table using parameterized query
sql = "INSERT INTO Routine (routineId, userId, name, targetArea, details) VALUES (?, ?, ?, ?, ?)"
cursor.execute(sql, (routineId, userId, name, targetArea, details))

#Commit Changes
conn.commit()

#Verify
cursor.execute("SELECT * FROM Routine")
for row in cursor.fetchall():
    print(row)

#Progress User Input
#I could use some help on the check to see if the goal is completed.
goalId int(input("Please enter the ID for this goal:"))
userId int(input("Please enter your user ID:"))
description input("Please explain this goal:")
targetDate date(input("Please enter the intended completion date of this goal:"))

#Insert into the table using parameterized query
sql = "INSERT INTO Goal (goalId, userId, description, targetDate) VALUES (?, ?, ?, ?)"
cursor.execute(sql, (goalId, userId, description, targetDate))

#Commit Changes
conn.commit()

#Verify
cursor.execute("SELECT * FROM Goal")
for row in cursor.fetchall():
    print(row)

conn.close()
"""

#add:
#from . import log
#    app.register_blueprint(log.bp)
#to __init__.py at the end, but before "return app"

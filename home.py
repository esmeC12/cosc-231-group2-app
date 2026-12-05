#this blueprint is for the views: Home, Support

from flask import (
    Blueprint, flash, g, redirect, render_template, request, url_for
)

from .auth import login_required
from .db import get_db

from datetime import date

bp = Blueprint('home', __name__)

@bp.route('/')
@login_required
def index():
    return render_template('home/index.html')

@bp.route('/support', methods=('GET', 'POST'))
@login_required
def support():
    db = get_db()

    if request.method == 'POST':
        subject = request.form.get('subject', '').strip()
        message = request.form.get('message', '').strip()
        error = None

        if not subject:
            error = 'Subject is required.'
        elif not message:
            error = 'Please describe your issue.'

        if error is None:
            db.execute(
                'INSERT INTO SupportTicket (userId, subject, message, status)'
                ' VALUES (?, ?, ?, ?)',
                (g.user['userId'], subject, message, 'Open'),
            )
            db.commit()
            return redirect(url_for('home.support'))

        flash(error)

    #only show tickets for whoever is logged in, newest first
    tickets = db.execute(
        'SELECT ticketId, subject, message, status FROM SupportTicket'
        ' WHERE userId = ? ORDER BY ticketId DESC',
        (g.user['userId'],),
    ).fetchall()

    return render_template('home/support.html', tickets=tickets)

#list of achievements: name, level, what you have to do,
#the query that counts it, and how many you need
ACHIEVEMENTS = [
    ('First Workout', 'Bronze', 'Complete your first workout',
     'SELECT COUNT(*) FROM Workout WHERE userId = ?', 1),
    ('Goal Setter', 'Bronze', 'Set your first goal',
     'SELECT COUNT(*) FROM Goal WHERE userId = ?', 1),
    ('Routine Builder', 'Silver', 'Create your own routine',
     'SELECT COUNT(*) FROM Routine WHERE userId = ?', 1),
    ('Goal Crusher', 'Silver', 'Complete 5 goals',
     'SELECT COUNT(*) FROM Goal WHERE userId = ? AND completed = 1', 5),
    ('Workout Warrior', 'Gold', 'Complete 25 workouts',
     'SELECT COUNT(*) FROM Workout WHERE userId = ?', 25),
    ('Squad Goals', 'Gold', 'Add 5 friends',
     'SELECT COUNT(*) FROM Friend WHERE userId = ?', 5),
]

@bp.route('/achievements')
@login_required
def achievements():
    db = get_db()
    user_id = g.user['userId']

    #achievements this user already has saved
    saved = db.execute(
        'SELECT name FROM Achievement WHERE userId = ?', (user_id,)
    ).fetchall()
    saved_names = [row['name'] for row in saved]

    in_progress = []
    for name, level, description, query, needed in ACHIEVEMENTS:
        if name in saved_names:
            continue

        count = db.execute(query, (user_id,)).fetchone()[0]

        if count >= needed:
            #they just earned it, so save it with today's date
            db.execute(
                'INSERT INTO Achievement (userId, name, dateEarned) VALUES (?, ?, ?)',
                (user_id, name, date.today().isoformat()),
            )
        else:
            in_progress.append({
                'name': name, 'level': level, 'description': description,
                'count': count, 'needed': needed,
            })

    db.commit()

    #get everything they've earned (including anything just added)
    earned = []
    rows = db.execute(
        'SELECT name, dateEarned FROM Achievement WHERE userId = ? ORDER BY dateEarned DESC',
        (user_id,),
    ).fetchall()
    for row in rows:
        for name, level, description, query, needed in ACHIEVEMENTS:
            if name == row['name']:
                earned.append({
                    'name': name, 'level': level, 'description': description,
                    'dateEarned': row['dateEarned'],
                })

    return render_template('home/achievements.html', earned=earned, in_progress=in_progress)

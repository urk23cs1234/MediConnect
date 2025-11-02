from flask import Flask, render_template, request, redirect, url_for, session, flash
from models import db, User, Doctor, Appointment
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'replace-this-with-a-random-secret'  # change in prod
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# --- Simple auth helpers ---
def login_user(user):
    session['user_id'] = user.id
    session['user_name'] = user.name
    session['is_doctor'] = user.is_doctor

def current_user():
    uid = session.get('user_id')
    if not uid:
        return None
    return User.query.get(uid)

def logout_user():
    session.clear()


# ✅ make current_user() available to every template as "current_user"
@app.context_processor
def inject_current_user():
    return {'current_user': current_user()}


# --- Routes ---
@app.route('/')
def index():
    return render_template('index.html')


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user():
        return redirect(url_for('doctors'))

    if request.method == 'POST':
        name = request.form['name'].strip()
        email = request.form['email'].strip().lower()
        password = request.form['password']

        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'danger')
            return redirect(url_for('signup'))

        hashed = generate_password_hash(password)
        user = User(name=name, email=email, password=hashed, is_doctor=False)
        db.session.add(user)
        db.session.commit()
        login_user(user)
        flash('Welcome! You are signed up.', 'success')
        return redirect(url_for('doctors'))

    return render_template('signup.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user():
        return redirect(url_for('doctors'))

    if request.method == 'POST':
        email = request.form['email'].strip().lower()
        password = request.form['password']
        user = User.query.filter_by(email=email).first()

        if not user or not check_password_hash(user.password, password):
            flash('Invalid credentials', 'danger')
            return redirect(url_for('login'))

        login_user(user)
        flash('Logged in', 'success')
        return redirect(url_for('doctors'))

    return render_template('login.html')


@app.route('/logout')
def logout():
    logout_user()
    flash('Logged out', 'info')
    return redirect(url_for('index'))


@app.route('/doctors')
def doctors():
    query = request.args.get('query', '').strip()
    if query:
        doctors = Doctor.query.filter(
            (Doctor.name.ilike(f'%{query}%')) |
            (Doctor.specialization.ilike(f'%{query}%'))
        ).all()
    else:
        doctors = Doctor.query.all()
    return render_template('doctors.html', doctors=doctors, query=query)


@app.route('/doctor/<int:doctor_id>', methods=['GET', 'POST'])
def doctor_detail(doctor_id):
    doc = Doctor.query.get_or_404(doctor_id)
    if request.method == 'POST':
        user = current_user()
        if not user:
            flash('Please login to book', 'warning')
            return redirect(url_for('login'))

        date_str = request.form['date']
        time_str = request.form['time']
        note = request.form.get('note', '')

        try:
            dt = datetime.strptime(date_str + ' ' + time_str, '%Y-%m-%d %H:%M')
        except ValueError:
            flash('Invalid date/time format', 'danger')
            return redirect(url_for('doctor_detail', doctor_id=doc.id))

        if dt <= datetime.now():
            flash('Choose a future date/time', 'danger')
            return redirect(url_for('doctor_detail', doctor_id=doc.id))

        appt = Appointment(user_id=user.id, doctor_id=doc.id, appointment_datetime=dt, note=note)
        db.session.add(appt)
        db.session.commit()
        flash('Appointment booked!', 'success')
        return redirect(url_for('my_appointments'))

    return render_template('doctor_detail.html', doctor=doc)


@app.route('/my_appointments')
def my_appointments():
    user = current_user()
    if not user:
        flash('Please login', 'warning')
        return redirect(url_for('login'))

    appts = Appointment.query.filter_by(user_id=user.id).order_by(Appointment.appointment_datetime).all()
    return render_template('my_appointments.html', appointments=appts)


@app.route('/doctor_appointments/<int:doctor_id>')
def doctor_appointments(doctor_id):
    doc = Doctor.query.get_or_404(doctor_id)
    appts = Appointment.query.filter_by(doctor_id=doctor_id).order_by(Appointment.appointment_datetime).all()
    return render_template('doctor_appointments.html', doctor=doc, appointments=appts)


@app.route('/delete_appointment/<int:appt_id>', methods=['POST'])
def delete_appointment(appt_id):
    user = current_user()
    if not user:
        flash('Please login first', 'warning')
        return redirect(url_for('login'))

    appt = Appointment.query.get_or_404(appt_id)

    if appt.user_id != user.id and not user.is_doctor:
        flash('Unauthorized action!', 'danger')
        return redirect(url_for('my_appointments'))

    db.session.delete(appt)
    db.session.commit()
    flash('Appointment deleted successfully!', 'success')

    if user.is_doctor:
        return redirect(url_for('doctor_appointments', doctor_id=user.id))
    return redirect(url_for('my_appointments'))


if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=True, host='0.0.0.0', port=port)

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from app.models import User, Job  # <-- Import Job here
from app.app import db, bcrypt

general_bp = Blueprint('general_bp', __name__)

@general_bp.route('/')
def index():
    latest_jobs = Job.query.order_by(Job.posted_at.desc()).limit(5).all()
    return render_template('index.html', latest_jobs=latest_jobs)


@general_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            flash('Login successful!', 'success')

            # redirect based on role
            if user.role == 'Admin':
                return redirect(url_for('admin_bp.dashboard'))
            elif user.role == 'Employer':
                return redirect(url_for('employer_bp.dashboard'))
            elif user.role == 'Talent':
                return redirect(url_for('talent_bp.dashboard'))
            else:
                return redirect(url_for('general_bp.index'))

        else:
            flash('Invalid email or password.', 'error')
            return redirect(url_for('general_bp.login'))

    return render_template('login.html')


@general_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role')

        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('Email already registered.', 'error')
            return redirect(url_for('general_bp.register'))

        hashed_pw = generate_password_hash(password)
        new_user = User(name=name, email=email, password=hashed_pw, role=role)

        db.session.add(new_user)
        db.session.commit()

        flash('Registration successful! You can now log in.', 'success')
        return redirect(url_for('general_bp.login'))

    return render_template('register.html')

@general_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('general_bp.login'))

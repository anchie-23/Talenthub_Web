from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()

# --------------------------
# User Table
# --------------------------
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(50), nullable=False)  # 'Admin', 'Employer', 'Talent'
    status = db.Column(db.String(20), nullable=False, default='active')  # 'active', 'banned', 'suspended'
    profile_photo = db.Column(
    db.String(200),
    nullable=True,
    default="uploads/default/default_profile.jpg"
    )

    cover_photo = db.Column(
    db.String(200),
    nullable=True,
    default="uploads/default/default_cover.jpg"
    )

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    talent_profile = db.relationship('TalentProfile', backref='user', uselist=False)
    employer_profile = db.relationship('EmployerProfile', backref='user', uselist=False)
    jobs = db.relationship('Job', backref='employer', lazy=True)
    applications = db.relationship('Application', backref='talent', lazy=True)

    def __repr__(self):
        return f"<User {self.name} ({self.role})>"

# --------------------------
# Talent Profile Table
# --------------------------
class TalentProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    bio = db.Column(db.Text, nullable=True)
    skills = db.Column(db.Text, nullable=True)  # comma-separated or JSON string
    experience = db.Column(db.String(150), nullable=True)
    
    # NEW: One-to-one relationship with Portfolio
    portfolio = db.relationship('Portfolio', backref='talent_profile', uselist=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# --------------------------
# Employer Profile Table
# --------------------------
class EmployerProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    type = db.Column(db.String(20), nullable=False, default='company')  # 'company' or 'individual'
    company_name = db.Column(db.String(150), nullable=True)
    company_description = db.Column(db.Text, nullable=True)
    website = db.Column(db.String(250), nullable=True)
    location = db.Column(db.String(150), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# --------------------------
# Job Table
# --------------------------
class Job(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    employer_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    salary = db.Column(db.String(150), nullable=True)
    requirements = db.Column(db.Text, nullable=True)
    posted_at = db.Column(db.DateTime, default=datetime.utcnow)
    deadline = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.String(50), default='active')  # active, filled, closed

    applications = db.relationship('Application', backref='job', lazy=True)

# --------------------------
# Application Table
# --------------------------
class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey('job.id'), nullable=False)
    talent_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    cover_letter = db.Column(db.Text, nullable=True)
    resume_link = db.Column(db.String(250), nullable=True)
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)

# --------------------------
# Portfolio Table
# --------------------------
class Portfolio(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    talent_id = db.Column(db.Integer, db.ForeignKey('talent_profile.id'), nullable=False)
    title = db.Column(db.String(150), nullable=False, default="My Portfolio")
    description = db.Column(db.Text, nullable=True)

    # One portfolio → many portfolio items
    items = db.relationship('PortfolioItem', backref='portfolio', cascade="all, delete-orphan")

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# --------------------------
# Portfolio Item Table
# --------------------------
class PortfolioItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    portfolio_id = db.Column(db.Integer, db.ForeignKey('portfolio.id'), nullable=False)
    title = db.Column(db.String(150), nullable=True)
    description = db.Column(db.Text, nullable=True)
    image_path = db.Column(db.String(250), nullable=True)
    project_link = db.Column(db.String(250), nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    
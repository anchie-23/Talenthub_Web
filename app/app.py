from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from flask_migrate import Migrate
from app.models import db
import os

bcrypt = Bcrypt()
login_manager = LoginManager()
migrate = Migrate()

def create_app():
    app = Flask(__name__, instance_relative_config=True)
    app.config['SECRET_KEY'] = 'yoursecretkeyhere'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///talenthub.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Upload folder (store uploads under the package `static/uploads` directory)
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    app.config['UPLOAD_FOLDER'] = os.path.join(BASE_DIR, "static", "uploads")
    app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5 MB

    # Initialize extensions with app
    db.init_app(app)
    bcrypt.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)

    # Import models so Flask-Migrate can detect them
    from app import models

    # Import and register blueprints
    from app.routes.general_routes import general_bp
    from app.routes.admin_routes import admin_bp
    from app.routes.talent_routes import talent_bp
    from app.routes.employer_routes import employer_bp

    app.register_blueprint(general_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(talent_bp)
    app.register_blueprint(employer_bp)

    # User loader for Flask-Login
    from app.models import User
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Ensure instance folder exists (for the database)
    os.makedirs(app.instance_path, exist_ok=True)

    # Create tables after db is initialized
    with app.app_context():
        db.create_all()

    return app

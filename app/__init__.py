from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

db = SQLAlchemy()
migrate = Migrate()

def create_app(config_name='default'):
    app = Flask(__name__)
    
    # Load configuration
    from config import config
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    
    # Register blueprints
    from app.routes.main import main_bp
    from app.routes.skills import skills_bp
    from app.routes.exercises import exercises_bp
    
    app.register_blueprint(main_bp)
    app.register_blueprint(skills_bp, url_prefix='/skills')
    app.register_blueprint(exercises_bp, url_prefix='/exercises')
    
    return app

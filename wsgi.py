"""
WSGI entry point for production deployment.
This file is used by Gunicorn to start the Flask application.
"""

import os
from app import create_app, db

# Create the Flask application instance
app = create_app(os.getenv('FLASK_CONFIG') or 'production')

# Initialize database tables on startup
with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run()

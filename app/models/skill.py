from datetime import datetime
from app import db

class Skill(db.Model):
    __tablename__ = 'skills'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship with exercises
    exercises = db.relationship('Exercise', backref='skill', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Skill {self.name}>'
    
    def get_due_exercises_count(self):
        """Get count of exercises that are due for review"""
        from .exercise import Exercise
        return Exercise.query.filter(
            Exercise.skill_id == self.id,
            Exercise.due_date <= datetime.utcnow()
        ).count()
    
    def get_new_exercises_count(self):
        """Get count of exercises that haven't been reviewed yet"""
        from .exercise import Exercise
        return Exercise.query.filter(
            Exercise.skill_id == self.id,
            Exercise.due_date.is_(None)
        ).count()
    
    def get_total_exercises_count(self):
        """Get total count of exercises in this skill"""
        return len(self.exercises)

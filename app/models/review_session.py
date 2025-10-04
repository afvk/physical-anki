from datetime import datetime
from app import db

class ReviewSession(db.Model):
    __tablename__ = 'review_sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    skill_id = db.Column(db.Integer, db.ForeignKey('skills.id'), nullable=False)
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    exercises_reviewed = db.Column(db.Integer, default=0)
    session_duration = db.Column(db.Integer)  # Duration in seconds
    
    # Relationship
    skill = db.relationship('Skill', backref='review_sessions')
    
    def __repr__(self):
        return f'<ReviewSession {self.id} for {self.skill.name if self.skill else "Unknown"}>'
    
    def is_completed(self):
        """Check if the review session is completed"""
        return self.completed_at is not None
    
    def complete_session(self):
        """Mark the session as completed and calculate duration"""
        if not self.is_completed():
            self.completed_at = datetime.utcnow()
            duration = self.completed_at - self.started_at
            self.session_duration = int(duration.total_seconds())
            db.session.commit()
    
    def get_duration_minutes(self):
        """Get session duration in minutes"""
        if self.session_duration:
            return round(self.session_duration / 60, 1)
        return 0

from datetime import datetime, timedelta
from app import db

class Exercise(db.Model):
    __tablename__ = 'exercises'
    
    id = db.Column(db.Integer, primary_key=True)
    skill_id = db.Column(db.Integer, db.ForeignKey('skills.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    link = db.Column(db.String(500))  # URL to video/resource
    
    # Spaced repetition fields
    due_date = db.Column(db.DateTime)  # NULL for new exercises
    interval_days = db.Column(db.Integer)  # NULL for new exercises
    last_reviewed = db.Column(db.DateTime)
    times_reviewed = db.Column(db.Integer, default=0)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Exercise {self.name}>'
    
    def is_due(self):
        """Check if exercise is due for review"""
        if self.due_date is None:
            return False  # New exercises are handled separately
        return self.due_date <= datetime.utcnow()
    
    def is_new(self):
        """Check if exercise is new (never reviewed)"""
        return self.due_date is None
    
    def days_overdue(self):
        """Calculate how many days overdue this exercise is"""
        if not self.is_due():
            return 0
        return (datetime.utcnow() - self.due_date).days
    
    def update_after_review(self, difficulty):
        """Update exercise after review based on difficulty"""
        now = datetime.utcnow()
        
        # If this is a new exercise, start with 1 day interval
        if self.is_new():
            self.interval_days = 1
        else:
            # Adjust interval based on difficulty
            if difficulty == 'reset':
                self.interval_days = 1
            elif difficulty == 'hard':
                self.interval_days = max(1, int(self.interval_days * 0.7))
            elif difficulty == 'medium':
                # Keep same interval
                pass
            elif difficulty == 'easy':
                self.interval_days = int(self.interval_days * 1.3)
        
        # Update tracking fields
        self.last_reviewed = now
        self.times_reviewed += 1
        self.due_date = now + timedelta(days=self.interval_days)
        
        db.session.commit()

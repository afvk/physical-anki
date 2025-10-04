from datetime import datetime, timedelta
from app import db
from app.spaced_repetition_config import SpacedRepetitionConfig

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
        config = SpacedRepetitionConfig
        
        # If this is a new exercise, start with initial interval
        if self.is_new():
            self.interval_days = config.INITIAL_INTERVAL
        else:
            # Adjust interval based on difficulty
            if difficulty == 'reset':
                self.interval_days = config.RESET_INTERVAL
            elif difficulty == 'hard':
                new_interval = int(self.interval_days * config.HARD_FACTOR)
                self.interval_days = max(config.MIN_INTERVAL, new_interval)
            elif difficulty == 'medium':
                # Keep same interval (but ensure it's within bounds)
                self.interval_days = max(config.MIN_INTERVAL, min(config.MAX_INTERVAL, self.interval_days))
            elif difficulty == 'easy':
                new_interval = int(self.interval_days * config.EASY_FACTOR)
                self.interval_days = min(config.MAX_INTERVAL, new_interval)
        
        # Ensure interval is always within bounds
        self.interval_days = max(config.MIN_INTERVAL, min(config.MAX_INTERVAL, self.interval_days))
        
        # Update tracking fields
        self.last_reviewed = now
        self.times_reviewed = (self.times_reviewed or 0) + 1
        self.due_date = now + timedelta(days=self.interval_days)
        
        db.session.commit()

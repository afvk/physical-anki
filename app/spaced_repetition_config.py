"""
Spaced Repetition Configuration

This module contains all configurable parameters for the spaced repetition algorithm.
Modify these values to adjust how the system schedules exercise reviews.
"""

class SpacedRepetitionConfig:
    """Configuration for spaced repetition algorithm"""
    
    # Difficulty multipliers - these affect how intervals change based on performance
    HARD_FACTOR = 0.4       # Multiply interval by this when exercise is hard (more frequent reviews)
    EASY_FACTOR = 1.7       # Multiply interval by this when exercise is easy (less frequent reviews)
    
    # Interval settings (in days)
    RESET_INTERVAL = 1      # Interval to use when resetting an exercise
    INITIAL_INTERVAL = 1    # Starting interval for new exercises after first review
    MIN_INTERVAL = 1        # Minimum interval (prevents going below 1 day)
    MAX_INTERVAL = 365      # Maximum interval (prevents extremely long gaps)
    
    # Advanced settings for future enhancements
    OVERDUE_PENALTY = 0.9   # Additional reduction for overdue exercises (not yet implemented)
    NEW_EXERCISE_BONUS = 1.0  # Multiplier for first-time exercises (not yet implemented)
    
    @classmethod
    def get_factor_display(cls, difficulty):
        """Get display string for difficulty factor (used in templates)"""
        if difficulty == 'hard':
            return f"×{cls.HARD_FACTOR}"
        elif difficulty == 'easy':
            return f"×{cls.EASY_FACTOR}"
        elif difficulty == 'reset':
            return f"{cls.RESET_INTERVAL}d"
        elif difficulty == 'medium':
            return "same interval"
        else:
            return "unknown"
    
    @classmethod
    def get_all_factors(cls):
        """Get all factors as a dictionary (useful for templates)"""
        return {
            'hard': cls.HARD_FACTOR,
            'easy': cls.EASY_FACTOR,
            'reset': cls.RESET_INTERVAL,
            'initial': cls.INITIAL_INTERVAL,
            'min': cls.MIN_INTERVAL,
            'max': cls.MAX_INTERVAL
        }

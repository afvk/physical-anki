import pytest
from datetime import datetime, timedelta
from app import create_app, db
from app.models import Skill, Exercise, ReviewSession
from app.spaced_repetition_config import SpacedRepetitionConfig

@pytest.fixture
def app():
    """Create and configure a test app."""
    app = create_app('testing')
    
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()

@pytest.fixture
def client(app):
    """Create a test client."""
    return app.test_client()

@pytest.fixture
def sample_skill():
    """Create a sample skill for testing."""
    return Skill(name='Guitar', description='Learning guitar basics')

@pytest.fixture
def sample_exercise():
    """Create a sample exercise for testing."""
    return Exercise(
        name='C Major Scale',
        description='Practice ascending and descending',
        link='https://example.com/video'
    )

class TestSkill:
    def test_skill_creation(self, app):
        """Test creating a skill."""
        with app.app_context():
            skill = Skill(name='Dancing', description='Salsa dancing basics')
            db.session.add(skill)
            db.session.commit()
            
            assert skill.id is not None
            assert skill.name == 'Dancing'
            assert skill.description == 'Salsa dancing basics'
            assert skill.created_at is not None

    def test_skill_repr(self, app, sample_skill):
        """Test skill string representation."""
        with app.app_context():
            assert str(sample_skill) == '<Skill Guitar>'

    def test_get_due_exercises_count(self, app, sample_skill):
        """Test counting due exercises."""
        with app.app_context():
            # Add skill to session first
            db.session.add(sample_skill)
            db.session.commit()
            
            # Create a due exercise
            due_exercise = Exercise(
                skill_id=sample_skill.id,
                name='Due Exercise',
                due_date=datetime.utcnow() - timedelta(days=1),
                interval_days=1
            )
            db.session.add(due_exercise)
            db.session.commit()
            
            assert sample_skill.get_due_exercises_count() == 1

    def test_get_new_exercises_count(self, app, sample_skill, sample_exercise):
        """Test counting new exercises."""
        with app.app_context():
            # Add skill to session first
            db.session.add(sample_skill)
            db.session.commit()
            
            # Add exercise with skill_id
            sample_exercise.skill_id = sample_skill.id
            db.session.add(sample_exercise)
            db.session.commit()
            
            # sample_exercise is new (no due_date)
            assert sample_skill.get_new_exercises_count() == 1

    def test_get_total_exercises_count(self, app, sample_skill, sample_exercise):
        """Test counting total exercises."""
        with app.app_context():
            # Add skill to session first
            db.session.add(sample_skill)
            db.session.commit()
            
            # Add exercise with skill_id
            sample_exercise.skill_id = sample_skill.id
            db.session.add(sample_exercise)
            db.session.commit()
            
            assert sample_skill.get_total_exercises_count() == 1

class TestExercise:
    def test_exercise_creation(self, app, sample_skill):
        """Test creating an exercise."""
        with app.app_context():
            # Add skill to session first
            db.session.add(sample_skill)
            db.session.commit()
            
            exercise = Exercise(
                skill_id=sample_skill.id,
                name='Barre Chord F',
                description='Practice clean transitions',
                link='https://youtube.com/watch?v=example'
            )
            db.session.add(exercise)
            db.session.commit()
            
            assert exercise.id is not None
            assert exercise.name == 'Barre Chord F'
            assert exercise.skill_id == sample_skill.id
            assert exercise.times_reviewed == 0

    def test_exercise_repr(self, app, sample_exercise):
        """Test exercise string representation."""
        with app.app_context():
            assert str(sample_exercise) == '<Exercise C Major Scale>'

    def test_is_new(self, app, sample_exercise):
        """Test checking if exercise is new."""
        with app.app_context():
            assert sample_exercise.is_new() is True
            
            # Make it not new
            sample_exercise.due_date = datetime.utcnow() + timedelta(days=1)
            db.session.commit()
            
            assert sample_exercise.is_new() is False

    def test_is_due(self, app, sample_exercise):
        """Test checking if exercise is due."""
        with app.app_context():
            # New exercise is not due
            assert sample_exercise.is_due() is False
            
            # Set as due
            sample_exercise.due_date = datetime.utcnow() - timedelta(hours=1)
            db.session.commit()
            
            assert sample_exercise.is_due() is True

    def test_days_overdue(self, app, sample_exercise):
        """Test calculating days overdue."""
        with app.app_context():
            # New exercise is not overdue
            assert sample_exercise.days_overdue() == 0
            
            # Set as 2 days overdue
            sample_exercise.due_date = datetime.utcnow() - timedelta(days=2)
            db.session.commit()
            
            assert sample_exercise.days_overdue() == 2

    def test_update_after_review_new_exercise(self, app, sample_exercise):
        """Test updating a new exercise after review."""
        with app.app_context():
            # Review as medium difficulty
            sample_exercise.update_after_review('medium')
            
            assert sample_exercise.interval_days == SpacedRepetitionConfig.INITIAL_INTERVAL
            assert sample_exercise.times_reviewed == 1
            assert sample_exercise.last_reviewed is not None
            assert sample_exercise.due_date is not None

    def test_update_after_review_existing_exercise(self, app, sample_exercise):
        """Test updating an existing exercise after review."""
        with app.app_context():
            # Set up as existing exercise
            sample_exercise.interval_days = 2
            sample_exercise.due_date = datetime.utcnow()
            sample_exercise.times_reviewed = 1
            db.session.commit()
            
            # Review as hard
            sample_exercise.update_after_review('hard')
            
            expected_interval = max(SpacedRepetitionConfig.MIN_INTERVAL, int(2 * SpacedRepetitionConfig.HARD_FACTOR))
            assert sample_exercise.interval_days == expected_interval
            assert sample_exercise.times_reviewed == 2

    def test_update_after_review_easy(self, app, sample_exercise):
        """Test updating exercise with easy rating."""
        with app.app_context():
            # Set up as existing exercise
            sample_exercise.interval_days = 3
            sample_exercise.due_date = datetime.utcnow()
            db.session.commit()
            
            # Review as easy
            sample_exercise.update_after_review('easy')
            
            expected_interval = min(SpacedRepetitionConfig.MAX_INTERVAL, int(3 * SpacedRepetitionConfig.EASY_FACTOR))
            assert sample_exercise.interval_days == expected_interval

    def test_update_after_review_reset(self, app, sample_exercise):
        """Test resetting exercise."""
        with app.app_context():
            # Set up as existing exercise
            sample_exercise.interval_days = 10
            sample_exercise.due_date = datetime.utcnow()
            db.session.commit()
            
            # Reset
            sample_exercise.update_after_review('reset')
            
            assert sample_exercise.interval_days == SpacedRepetitionConfig.RESET_INTERVAL

class TestReviewSession:
    def test_review_session_creation(self, app, sample_skill):
        """Test creating a review session."""
        with app.app_context():
            # Add skill to session first
            db.session.add(sample_skill)
            db.session.commit()
            
            session = ReviewSession(skill_id=sample_skill.id)
            db.session.add(session)
            db.session.commit()
            
            assert session.id is not None
            assert session.skill_id == sample_skill.id
            assert session.started_at is not None
            assert session.exercises_reviewed == 0

    def test_review_session_repr(self, app, sample_skill):
        """Test review session string representation."""
        with app.app_context():
            # Add skill to session first
            db.session.add(sample_skill)
            db.session.commit()
            
            session = ReviewSession(skill_id=sample_skill.id)
            db.session.add(session)
            db.session.commit()
            
            assert 'ReviewSession' in str(session)
            assert 'Guitar' in str(session)

    def test_is_completed(self, app, sample_skill):
        """Test checking if session is completed."""
        with app.app_context():
            # Add skill to session first
            db.session.add(sample_skill)
            db.session.commit()
            
            session = ReviewSession(skill_id=sample_skill.id)
            db.session.add(session)
            db.session.commit()
            
            assert session.is_completed() is False
            
            session.completed_at = datetime.utcnow()
            db.session.commit()
            
            assert session.is_completed() is True

    def test_complete_session(self, app, sample_skill):
        """Test completing a session."""
        with app.app_context():
            # Add skill to session first
            db.session.add(sample_skill)
            db.session.commit()
            
            session = ReviewSession(skill_id=sample_skill.id)
            db.session.add(session)
            db.session.commit()
            
            session.complete_session()
            
            assert session.completed_at is not None
            assert session.session_duration is not None
            assert session.session_duration >= 0

    def test_get_duration_minutes(self, app, sample_skill):
        """Test getting session duration in minutes."""
        with app.app_context():
            # Add skill to session first
            db.session.add(sample_skill)
            db.session.commit()
            
            session = ReviewSession(skill_id=sample_skill.id)
            session.session_duration = 120  # 2 minutes
            db.session.add(session)
            db.session.commit()
            
            assert session.get_duration_minutes() == 2.0

class TestSpacedRepetitionConfig:
    def test_config_values(self):
        """Test that configuration values are accessible and correct."""
        config = SpacedRepetitionConfig
        
        # Test default values
        assert config.HARD_FACTOR == 0.7
        assert config.EASY_FACTOR == 1.3
        assert config.RESET_INTERVAL == 1
        assert config.INITIAL_INTERVAL == 1
        assert config.MIN_INTERVAL == 1
        assert config.MAX_INTERVAL == 365
    
    def test_get_factor_display(self):
        """Test factor display strings."""
        config = SpacedRepetitionConfig
        
        assert config.get_factor_display('hard') == '×0.7'
        assert config.get_factor_display('easy') == '×1.3'
        assert config.get_factor_display('reset') == '1d'
        assert config.get_factor_display('medium') == 'same interval'
        assert config.get_factor_display('unknown') == 'unknown'
    
    def test_get_all_factors(self):
        """Test getting all factors as dictionary."""
        config = SpacedRepetitionConfig
        factors = config.get_all_factors()
        
        expected = {
            'hard': 0.7,
            'easy': 1.3,
            'reset': 1,
            'initial': 1,
            'min': 1,
            'max': 365
        }
        
        assert factors == expected

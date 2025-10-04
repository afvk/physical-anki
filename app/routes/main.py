from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from app import db
from app.models import Skill, Exercise, ReviewSession
from app.spaced_repetition_config import SpacedRepetitionConfig
from datetime import datetime

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """Home page showing all skills with their stats"""
    skills = Skill.query.all()
    return render_template('index.html', skills=skills)

@main_bp.route('/skill/<int:skill_id>')
def skill_detail(skill_id):
    """Skill detail page with review and manage options"""
    skill = Skill.query.get_or_404(skill_id)
    
    # Get counts for display
    due_count = skill.get_due_exercises_count()
    new_count = skill.get_new_exercises_count()
    total_count = skill.get_total_exercises_count()
    
    return render_template('skill_detail.html', 
                         skill=skill, 
                         due_count=due_count,
                         new_count=new_count,
                         total_count=total_count)

@main_bp.route('/skill/<int:skill_id>/review')
def start_review_session(skill_id):
    """Start a review session for a skill"""
    skill = Skill.query.get_or_404(skill_id)
    
    # Get due exercises (most overdue first)
    due_exercises = Exercise.query.filter(
        Exercise.skill_id == skill_id,
        Exercise.due_date <= datetime.utcnow()
    ).order_by(Exercise.due_date.asc()).all()
    
    # Get new exercises
    new_exercises = Exercise.query.filter(
        Exercise.skill_id == skill_id,
        Exercise.due_date.is_(None)
    ).order_by(Exercise.created_at.asc()).all()
    
    # Combine exercises (due first, then new)
    exercises_to_review = due_exercises + new_exercises
    
    if not exercises_to_review:
        flash('No exercises to review in this skill!', 'info')
        return redirect(url_for('main.skill_detail', skill_id=skill_id))
    
    # Create a new review session
    review_session = ReviewSession(skill_id=skill_id)
    db.session.add(review_session)
    db.session.commit()
    
    # Store session info
    session['review_session_id'] = review_session.id
    session['exercises_to_review'] = [ex.id for ex in exercises_to_review]
    session['current_exercise_index'] = 0
    
    return redirect(url_for('main.review_exercise'))

@main_bp.route('/review')
def review_exercise():
    """Show current exercise in review session"""
    if 'review_session_id' not in session:
        flash('No active review session', 'error')
        return redirect(url_for('main.index'))
    
    exercise_ids = session.get('exercises_to_review', [])
    current_index = session.get('current_exercise_index', 0)
    
    if current_index >= len(exercise_ids):
        # Session completed
        return redirect(url_for('main.complete_review_session'))
    
    exercise = Exercise.query.get(exercise_ids[current_index])
    if not exercise:
        flash('Exercise not found', 'error')
        return redirect(url_for('main.index'))
    
    total_exercises = len(exercise_ids)
    progress = {
        'current': current_index + 1,
        'total': total_exercises,
        'percentage': round(((current_index + 1) / total_exercises) * 100)
    }
    
    return render_template('review.html', 
                         exercise=exercise, 
                         progress=progress,
                         sr_config=SpacedRepetitionConfig.get_all_factors())

@main_bp.route('/review/answer/<difficulty>')
def answer_exercise(difficulty):
    """Process answer for current exercise"""
    if 'review_session_id' not in session:
        flash('No active review session', 'error')
        return redirect(url_for('main.index'))
    
    exercise_ids = session.get('exercises_to_review', [])
    current_index = session.get('current_exercise_index', 0)
    
    if current_index >= len(exercise_ids):
        return redirect(url_for('main.complete_review_session'))
    
    exercise = Exercise.query.get(exercise_ids[current_index])
    if exercise:
        # Update exercise based on difficulty
        exercise.update_after_review(difficulty)
        
        # Update session stats
        review_session = ReviewSession.query.get(session['review_session_id'])
        if review_session:
            review_session.exercises_reviewed += 1
            db.session.commit()
    
    # Move to next exercise
    session['current_exercise_index'] = current_index + 1
    
    return redirect(url_for('main.review_exercise'))

@main_bp.route('/review/complete')
def complete_review_session():
    """Complete the current review session"""
    if 'review_session_id' not in session:
        return redirect(url_for('main.index'))
    
    review_session = ReviewSession.query.get(session['review_session_id'])
    if review_session:
        review_session.complete_session()
        skill = review_session.skill
        
        # Clear session data
        session.pop('review_session_id', None)
        session.pop('exercises_to_review', None)
        session.pop('current_exercise_index', None)
        
        flash(f'Review session completed! Reviewed {review_session.exercises_reviewed} exercises in {review_session.get_duration_minutes()} minutes.', 'success')
        return redirect(url_for('main.skill_detail', skill_id=skill.id))
    
    return redirect(url_for('main.index'))

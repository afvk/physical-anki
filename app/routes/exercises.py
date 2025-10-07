from flask import Blueprint, render_template, redirect, url_for, flash, request
from app import db
from app.models import Skill, Exercise

exercises_bp = Blueprint('exercises', __name__)

@exercises_bp.route('/skill/<int:skill_id>')
def list_exercises(skill_id):
    """List all exercises for a skill"""
    skill = Skill.query.get_or_404(skill_id)
    exercises = Exercise.query.filter_by(skill_id=skill_id).order_by(Exercise.created_at.desc()).all()
    
    total_count = len(exercises)
    due_count = sum(1 for ex in exercises if ex.is_due())
    new_count = sum(1 for ex in exercises if ex.is_new())
    ready_count = due_count + new_count
    
    return render_template('exercises/list.html', 
                         skill=skill, 
                         exercises=exercises,
                         total_count=total_count,
                         due_count=due_count,
                         new_count=new_count,
                         ready_count=ready_count)

@exercises_bp.route('/skill/<int:skill_id>/new')
def new_exercise(skill_id):
    """Show form to create a new exercise"""
    skill = Skill.query.get_or_404(skill_id)
    return render_template('exercises/form.html', skill=skill, exercise=None, action='Create')

@exercises_bp.route('/skill/<int:skill_id>/create', methods=['POST'])
def create_exercise(skill_id):
    """Create a new exercise"""
    skill = Skill.query.get_or_404(skill_id)
    
    name = request.form.get('name', '').strip()
    description = request.form.get('description', '').strip()
    link = request.form.get('link', '').strip()
    
    if not name:
        flash('Exercise name is required', 'error')
        return render_template('exercises/form.html', skill=skill, exercise=None, action='Create')
    
    exercise = Exercise(
        skill_id=skill_id,
        name=name,
        description=description,
        link=link if link else None
    )
    
    db.session.add(exercise)
    db.session.commit()
    
    flash(f'Exercise "{name}" created successfully!', 'success')
    return redirect(url_for('exercises.list_exercises', skill_id=skill_id))

@exercises_bp.route('/<int:exercise_id>/edit')
def edit_exercise(exercise_id):
    """Show form to edit an exercise"""
    exercise = Exercise.query.get_or_404(exercise_id)
    return render_template('exercises/form.html', skill=exercise.skill, exercise=exercise, action='Edit')

@exercises_bp.route('/<int:exercise_id>/update', methods=['POST'])
def update_exercise(exercise_id):
    """Update an exercise"""
    exercise = Exercise.query.get_or_404(exercise_id)
    
    name = request.form.get('name', '').strip()
    description = request.form.get('description', '').strip()
    link = request.form.get('link', '').strip()
    
    if not name:
        flash('Exercise name is required', 'error')
        return render_template('exercises/form.html', skill=exercise.skill, exercise=exercise, action='Edit')
    
    exercise.name = name
    exercise.description = description
    exercise.link = link if link else None
    
    db.session.commit()
    
    flash(f'Exercise "{name}" updated successfully!', 'success')
    return redirect(url_for('exercises.list_exercises', skill_id=exercise.skill_id))

@exercises_bp.route('/<int:exercise_id>/delete', methods=['POST'])
def delete_exercise(exercise_id):
    """Delete an exercise"""
    exercise = Exercise.query.get_or_404(exercise_id)
    exercise_name = exercise.name
    skill_id = exercise.skill_id
    
    db.session.delete(exercise)
    db.session.commit()
    
    flash(f'Exercise "{exercise_name}" deleted successfully!', 'success')
    return redirect(url_for('exercises.list_exercises', skill_id=skill_id))

@exercises_bp.route('/<int:exercise_id>/confirm-delete')
def confirm_delete_exercise(exercise_id):
    """Show confirmation page for deleting an exercise"""
    exercise = Exercise.query.get_or_404(exercise_id)
    return render_template('exercises/confirm_delete.html', exercise=exercise)

@exercises_bp.route('/<int:exercise_id>/reset', methods=['POST'])
def reset_exercise(exercise_id):
    """Reset an exercise's progress"""
    exercise = Exercise.query.get_or_404(exercise_id)
    
    # Reset spaced repetition data
    exercise.due_date = None
    exercise.interval_days = None
    exercise.last_reviewed = None
    exercise.times_reviewed = 0
    
    db.session.commit()
    
    flash(f'Exercise "{exercise.name}" progress reset successfully!', 'success')
    return redirect(url_for('exercises.list_exercises', skill_id=exercise.skill_id))

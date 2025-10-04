from flask import Blueprint, render_template, redirect, url_for, flash, request
from app import db
from app.models import Skill

skills_bp = Blueprint('skills', __name__)

@skills_bp.route('/')
def list_skills():
    """List all skills"""
    skills = Skill.query.all()
    return render_template('skills/list.html', skills=skills)

@skills_bp.route('/new')
def new_skill():
    """Show form to create a new skill"""
    return render_template('skills/form.html', skill=None, action='Create')

@skills_bp.route('/create', methods=['POST'])
def create_skill():
    """Create a new skill"""
    name = request.form.get('name', '').strip()
    description = request.form.get('description', '').strip()
    
    if not name:
        flash('Skill name is required', 'error')
        return render_template('skills/form.html', skill=None, action='Create')
    
    # Check if skill name already exists
    existing_skill = Skill.query.filter_by(name=name).first()
    if existing_skill:
        flash('A skill with this name already exists', 'error')
        return render_template('skills/form.html', skill=None, action='Create')
    
    skill = Skill(name=name, description=description)
    db.session.add(skill)
    db.session.commit()
    
    flash(f'Skill "{name}" created successfully!', 'success')
    return redirect(url_for('main.skill_detail', skill_id=skill.id))

@skills_bp.route('/<int:skill_id>/edit')
def edit_skill(skill_id):
    """Show form to edit a skill"""
    skill = Skill.query.get_or_404(skill_id)
    return render_template('skills/form.html', skill=skill, action='Edit')

@skills_bp.route('/<int:skill_id>/update', methods=['POST'])
def update_skill(skill_id):
    """Update a skill"""
    skill = Skill.query.get_or_404(skill_id)
    
    name = request.form.get('name', '').strip()
    description = request.form.get('description', '').strip()
    
    if not name:
        flash('Skill name is required', 'error')
        return render_template('skills/form.html', skill=skill, action='Edit')
    
    # Check if skill name already exists (excluding current skill)
    existing_skill = Skill.query.filter(Skill.name == name, Skill.id != skill_id).first()
    if existing_skill:
        flash('A skill with this name already exists', 'error')
        return render_template('skills/form.html', skill=skill, action='Edit')
    
    skill.name = name
    skill.description = description
    db.session.commit()
    
    flash(f'Skill "{name}" updated successfully!', 'success')
    return redirect(url_for('main.skill_detail', skill_id=skill.id))

@skills_bp.route('/<int:skill_id>/delete', methods=['POST'])
def delete_skill(skill_id):
    """Delete a skill and all its exercises"""
    skill = Skill.query.get_or_404(skill_id)
    skill_name = skill.name
    
    # Check if skill has exercises
    exercise_count = len(skill.exercises)
    
    db.session.delete(skill)
    db.session.commit()
    
    if exercise_count > 0:
        flash(f'Skill "{skill_name}" and its {exercise_count} exercises deleted successfully!', 'success')
    else:
        flash(f'Skill "{skill_name}" deleted successfully!', 'success')
    
    return redirect(url_for('main.index'))

@skills_bp.route('/<int:skill_id>/confirm-delete')
def confirm_delete_skill(skill_id):
    """Show confirmation page for deleting a skill"""
    skill = Skill.query.get_or_404(skill_id)
    exercise_count = len(skill.exercises)
    return render_template('skills/confirm_delete.html', skill=skill, exercise_count=exercise_count)

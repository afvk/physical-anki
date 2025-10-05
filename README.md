# Exercise App - Spaced Repetition for Physical Skills

A Flask-based web application that applies spaced repetition principles to physical skill practice, similar to Anki but designed for exercises like dancing, music, sports, and other physical activities.

## Features

### Functionality
- **Skills Management**: Create and organize different skill categories (e.g., Guitar, Dancing, Piano)
- **Exercise Management**: Add, edit, and delete exercises within each skill
- **Spaced Repetition System**: Intelligent scheduling based on performance
- **Review Sessions**: Anki-like review interface with progress tracking

### Spaced Repetition Algorithm
- **Four Difficulty Levels**:
  - **Reset**: Start over (1 day interval)
  - **Hard**: More frequent practice (×0.7 multiplier)
  - **Medium**: Keep same interval
  - **Easy**: Less frequent practice (×1.3 multiplier)
- **New Exercise Handling**: Starts with 1-day interval after first review
- **Overdue Prioritization**: Most overdue exercises shown first

### User Interface
- **Home Dashboard**: Overview of all skills with due/new exercise counts
- **Skill Detail Pages**: Individual skill management and review options
- **Review Interface**: Clean, distraction-free exercise review
- **Exercise Management**: Full CRUD operations for exercises
- **Progress Tracking**: View review history and intervals

## Installation

### Setup Instructions

1. **Clone or download the project**
   ```bash
   cd exercise_app
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize the database**
   ```bash
   python run.py
   ```
   The application will automatically create the SQLite database on first run.

5. **Access the application**
   Open your web browser and navigate to: `http://localhost:5000`

## Usage Guide

### Getting Started

1. **Create Your First Skill**
   - Click "Add New Skill" on the home page
   - Enter a name (e.g., "Guitar", "Salsa")
   - Add an optional description
   - Save the skill

2. **Add Exercises**
   - Navigate to your skill's detail page
   - Click "Manage Exercises"
   - Add exercises with descriptive names and optional reference links
   - Examples:
     - "C Major Scale - Ascending/Descending"
     - "Salsa Basic Step with Timing"
     - "Barre Chord F Major - Clean Transitions"

3. **Start Reviewing**
   - Return to the skill detail page
   - Click "Start Review Session"
   - Review each exercise and rate your performance
   - The app will schedule the next review based on your rating

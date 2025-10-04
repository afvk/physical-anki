# Exercise App - Spaced Repetition for Physical Skills

A Flask-based web application that applies spaced repetition principles to physical skill practice, similar to Anki but designed for exercises like dancing, music, sports, and other physical activities.

## Features

### Core Functionality
- **Skills Management**: Create and organize different skill categories (e.g., Guitar, Dancing, Piano)
- **Exercise Management**: Add, edit, and delete exercises within each skill
- **Spaced Repetition System**: Intelligent scheduling based on performance
- **Review Sessions**: Anki-like review interface with progress tracking
- **Mobile-Responsive Design**: Optimized for phone and tablet use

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

## Technology Stack

- **Backend**: Flask 2.3.3 with SQLAlchemy ORM
- **Database**: SQLite (easily upgradeable to PostgreSQL)
- **Frontend**: Bootstrap 5.3.0 with custom CSS
- **JavaScript**: Vanilla JS with Bootstrap components
- **Testing**: pytest with Flask-specific extensions

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Setup Instructions

1. **Clone or download the project**
   ```bash
   cd exercise_app
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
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
   - Enter a name (e.g., "Guitar", "Salsa Dancing")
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

### Best Practices

#### Creating Effective Exercises
- **Be Specific**: "Practice pentatonic scale position 1 at 120 BPM" vs "Practice scales"
- **Include Key Details**: Tempo, technique focus, common mistakes to avoid
- **Add Reference Links**: YouTube tutorials, sheet music, instructional articles
- **Break Down Complex Skills**: Create separate exercises for different aspects

#### Using the Review System
- **Be Honest**: Rate your actual performance, not your desired performance
- **Use Reset Sparingly**: Only when you've completely forgotten the exercise
- **Hard vs Medium**: Use "Hard" when you struggled, "Medium" when adequate
- **Easy Rating**: Reserve for exercises you performed confidently and smoothly

## Project Structure

```
exercise_app/
├── app/
│   ├── __init__.py              # Flask app factory
│   ├── models/                  # Database models
│   │   ├── skill.py            # Skill model
│   │   ├── exercise.py         # Exercise model
│   │   └── review_session.py   # Review session tracking
│   ├── routes/                  # URL routes and views
│   │   ├── main.py             # Home and review routes
│   │   ├── skills.py           # Skill management routes
│   │   └── exercises.py        # Exercise management routes
│   ├── templates/               # HTML templates
│   │   ├── base.html           # Base template
│   │   ├── index.html          # Home page
│   │   ├── skill_detail.html   # Skill detail page
│   │   ├── review.html         # Review interface
│   │   ├── skills/             # Skill templates
│   │   └── exercises/          # Exercise templates
│   └── static/                  # Static files
│       ├── css/style.css       # Custom styles
│       └── js/app.js           # JavaScript functionality
├── tests/                       # Test files
├── config.py                    # Configuration settings
├── requirements.txt             # Python dependencies
├── run.py                      # Application entry point
└── README.md                   # This file
```

## Database Schema

### Skills Table
- `id`: Primary key
- `name`: Skill name (unique)
- `description`: Optional description
- `created_at`: Creation timestamp

### Exercises Table
- `id`: Primary key
- `skill_id`: Foreign key to Skills
- `name`: Exercise name
- `description`: Optional description
- `link`: Optional reference URL
- `due_date`: Next review date (NULL for new)
- `interval_days`: Current interval (NULL for new)
- `last_reviewed`: Last review timestamp
- `times_reviewed`: Review count
- `created_at`: Creation timestamp

### Review Sessions Table
- `id`: Primary key
- `skill_id`: Foreign key to Skills
- `started_at`: Session start time
- `completed_at`: Session completion time
- `exercises_reviewed`: Number of exercises reviewed
- `session_duration`: Duration in seconds

## Development

### Running Tests
```bash
pytest
```

### Development Mode
The application runs in debug mode by default when using `python run.py`. This enables:
- Automatic reloading on code changes
- Detailed error messages
- Debug toolbar (if installed)

### Configuration
- **Development**: Uses SQLite database in project directory
- **Testing**: Uses separate test database
- **Production**: Configurable via environment variables

## Customization

### Spaced Repetition Algorithm
The algorithm can be customized by modifying the `update_after_review` method in `app/models/exercise.py`:
- Adjust multipliers (currently 0.7 for hard, 1.3 for easy)
- Change initial interval (currently 1 day)
- Modify minimum interval constraints

### Styling
Custom styles are in `app/static/css/style.css`. The app uses Bootstrap 5 as the base framework with custom overrides for:
- Color scheme
- Card designs
- Button styles
- Mobile responsiveness

### Adding Features
The modular structure makes it easy to add new features:
- Add new routes in the appropriate blueprint
- Create corresponding templates
- Update models if database changes are needed
- Add tests for new functionality

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## License

This project is open source and available under the MIT License.

## Support

For questions, issues, or feature requests, please create an issue in the project repository.

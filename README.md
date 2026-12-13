# Ai-Base Myanmar Language Evaluation System

Flask-based Myanmar language assessment project based on the supplied development plan.

## Features
- Registration, login and logout
- Question bank: Grammar, Tense, Spelling, Proverbs, Reading
- MCQ assessment, automatic checking and score calculation
- Scikit-learn level classifier (Beginner to Advanced bands)
- Dashboard: overall score, level, category bar chart, strengths, weaknesses, recommendations, assessment history
- SQLAlchemy database models; SQLite by default and MySQL supported through `DATABASE_URL`

## Setup
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python scripts/train_model.py
python run.py
```
Open http://127.0.0.1:5000

## MySQL
Create a database with UTF-8 support, then set in `.env`:
```env
DATABASE_URL=mysql+pymysql://username:password@localhost/myanmar_eval?charset=utf8mb4
```
The app creates tables on startup.

## Model and dataset
- `models/level_classifier.pkl`: trained Random Forest pipeline
- `data/training_dataset.csv`: generated synthetic training dataset
- `models/evaluation.txt`: holdout evaluation report

**Important limitation:** the supplied project plan does not contain a real labelled learner dataset. The included model is trained on synthetic demonstration data whose labels are derived from score thresholds. Its reported test score is not evidence of real-world Myanmar-language proficiency accuracy. Replace the generated CSV with expert-labelled, consented assessment records and retrain before educational or production use.

## Myanmar NLP
The project is structured so Pyidaungsu / PyMyaNLP preprocessing can be integrated. They are optional and are not required for the current MCQ-based demo. The present question checker uses exact answer matching; it does not yet grade free-form essays or perform transformer-based semantic evaluation.

## Security / deployment notes
Set a strong `SECRET_KEY`, use HTTPS, configure production database credentials, disable Flask debug mode, and add CSRF protection, rate limiting, password reset and privacy/retention controls before public deployment.

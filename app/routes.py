import json
from collections import defaultdict
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from app import db, bcrypt
from app.models import User, Category, Question, Assessment, UserResult
from app.ml import predict_level

main = Blueprint("main", __name__)

@main.route("/")
def index():
    return render_template("index.html")

@main.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if len(username) < 3 or len(password) < 6:
            flash("Username အနည်းဆုံး ၃ လုံး၊ Password အနည်းဆုံး ၆ လုံး ဖြစ်ရပါမည်။")
        elif User.query.filter_by(username=username).first():
            flash("ဤ Username ကို အသုံးပြုပြီးဖြစ်သည်။")
        else:
            user = User(username=username, password_hash=bcrypt.generate_password_hash(password).decode())
            db.session.add(user); db.session.commit()
            login_user(user); return redirect(url_for("main.dashboard"))
    return render_template("auth.html", mode="Register")

@main.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = User.query.filter_by(username=request.form.get("username", "").strip()).first()
        if user and bcrypt.check_password_hash(user.password_hash, request.form.get("password", "")):
            login_user(user); return redirect(url_for("main.dashboard"))
        flash("Login အချက်အလက် မမှန်ပါ။")
    return render_template("auth.html", mode="Login")

@main.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("main.index"))

@main.route("/dashboard")
@login_required
def dashboard():
    assessments = Assessment.query.filter_by(user_id=current_user.id).order_by(Assessment.created_at.desc()).all()
    latest = assessments[0] if assessments else None
    results = UserResult.query.filter_by(assessment_id=latest.id).all() if latest else []
    labels = [r.category_name for r in results]
    values = [r.score for r in results]
    strengths = [r.category_name for r in results if r.score >= 70]
    weaknesses = [r.category_name for r in results if r.score < 50]
    recommendations = [f"{x} ကို ထပ်မံလေ့ကျင့်ပါ။" for x in weaknesses] or ["နေ့စဉ် စာဖတ်ခြင်းနှင့် ဝေါဟာရလေ့ကျင့်ခြင်းကို ဆက်လုပ်ပါ။"]
    return render_template("dashboard.html", assessments=assessments, latest=latest,
        labels=json.dumps(labels, ensure_ascii=False), values=json.dumps(values),
        strengths=strengths, weaknesses=weaknesses, recommendations=recommendations)

@main.route("/assessment", methods=["GET", "POST"])
@login_required
def assessment():
    questions = Question.query.all()
    if request.method == "POST":
        category_scores = defaultdict(lambda: [0, 0])
        for q in questions:
            selected = request.form.get(f"q_{q.id}", "")
            category_scores[q.category.name][1] += 1
            if selected == q.correct_answer:
                category_scores[q.category.name][0] += 1
        scores = {k: round(v[0] / v[1] * 100, 2) for k, v in category_scores.items()}
        total = round(sum(scores.values()) / len(scores), 2) if scores else 0
        level = predict_level(scores)
        record = Assessment(user_id=current_user.id, total_score=total, level=level)
        db.session.add(record); db.session.flush()
        for name, score in scores.items():
            db.session.add(UserResult(assessment_id=record.id, category_name=name, score=score))
        db.session.commit()
        flash(f"Assessment ပြီးဆုံးပါပြီ။ ရမှတ် {total}% — {level}")
        return redirect(url_for("main.dashboard"))
    return render_template("assessment.html", questions=questions)

@main.route("/health")
def health():
    return {"status": "ok"}

from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Subject(db.Model):
    __tablename__ = "subjects"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    slug = db.Column(db.String(50), unique=True, nullable=False)
    sort_order = db.Column(db.Integer, default=0)

    topics = db.relationship("Topic", backref="subject", lazy=True)


class Topic(db.Model):
    __tablename__ = "topics"

    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id"), nullable=False)
    unit = db.Column(db.String(80), nullable=False)          # örn: "Toplama"
    title = db.Column(db.String(120), nullable=False)        # örn: "Eldeli toplama"
    sort_order = db.Column(db.Integer, default=0)
    question_mode = db.Column(db.String(20), default="pool") # "pool" veya "dynamic"

    questions = db.relationship("Question", backref="topic", lazy=True)
    progress = db.relationship("Progress", backref="topic", lazy=True)


class Question(db.Model):
    __tablename__ = "questions"

    id = db.Column(db.Integer, primary_key=True)
    topic_id = db.Column(db.Integer, db.ForeignKey("topics.id"), nullable=False)
    difficulty = db.Column(db.Integer, nullable=False)       # 1-5
    qtype = db.Column(db.String(30), nullable=False)         # "multiple_choice", "input", "true_false"
    content = db.Column(db.Text, nullable=False)             # JSON metni
    correct_answer = db.Column(db.String(200), nullable=False)
    hint = db.Column(db.String(300), nullable=True)


class Progress(db.Model):
    __tablename__ = "progress"

    id = db.Column(db.Integer, primary_key=True)
    topic_id = db.Column(db.Integer, db.ForeignKey("topics.id"), nullable=False, unique=True)
    current_difficulty = db.Column(db.Integer, default=1)
    correct_streak = db.Column(db.Integer, default=0)
    wrong_streak = db.Column(db.Integer, default=0)
    total_correct = db.Column(db.Integer, default=0)
    total_wrong = db.Column(db.Integer, default=0)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Session(db.Model):
    __tablename__ = "sessions"

    id = db.Column(db.Integer, primary_key=True)
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    ended_at = db.Column(db.DateTime, nullable=True)
    score = db.Column(db.Integer, default=0)
    questions_answered = db.Column(db.Integer, default=0)
    correct_count = db.Column(db.Integer, default=0)   # <-- YENİ
    wrong_count = db.Column(db.Integer, default=0)     # <-- YENİ

class Badge(db.Model):
    __tablename__ = "badges"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(50), unique=True, nullable=False)  # "first_10", "math_master" gibi
    name = db.Column(db.String(100), nullable=False)              # "İlk 10 Doğru"
    description = db.Column(db.String(200), nullable=False)       # Kullanıcıya gösterilecek açıklama
    icon = db.Column(db.String(10), nullable=False)               # "🏅", "⭐" gibi emoji


class UserBadge(db.Model):
    __tablename__ = "user_badges"

    id = db.Column(db.Integer, primary_key=True)
    badge_id = db.Column(db.Integer, db.ForeignKey("badges.id"), nullable=False)
    earned_at = db.Column(db.DateTime, default=datetime.utcnow)

    badge = db.relationship("Badge")

class Problem(db.Model):
    __tablename__ = "problems"

    id = db.Column(db.Integer, primary_key=True)
    subject = db.Column(db.String(50), default="matematik") # <-- YENİ
    level = db.Column(db.Integer, default=2)
    text = db.Column(db.Text, nullable=False)
    emoji = db.Column(db.String(10), nullable=True)
    animation = db.Column(db.String(20), nullable=True)
    image_url = db.Column(db.String(300), nullable=True)
    steps = db.Column(db.Text, nullable=False)
    correct_answer = db.Column(db.String(50), nullable=False)
from dotenv import load_dotenv
from flask import Flask, render_template, jsonify, send_from_directory
import os
from models import db, Subject, Topic, Progress

load_dotenv()

# 1. UYGULAMA NESNESİ OLUŞTURULUR
app = Flask(__name__)
import json

@app.template_filter('from_json')
def from_json_filter(value):
    try:
        return json.loads(value)
    except (ValueError, TypeError):
        return {}
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-key")
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", "sqlite:///matematik.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# 2. VERİTABANI BAŞLATILIR
db.init_app(app)

with app.app_context():
    db.create_all()
    seed_all()
    # Rozetleri hazırla
    from services.achievements import seed_badges
    seed_badges()
    from seed_tum_dersler import seed_all

# 3. BLUEPRINT'LER (app tanımlandıktan SONRA) EKLENİR
from routes.practice import practice_bp
from routes.admin import admin_bp
from routes.games import games_bp

app.register_blueprint(practice_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(games_bp)


# 4. ROUTE'LAR
@app.route("/")
def index():
    subjects = Subject.query.order_by(Subject.sort_order).all()
    return render_template("index.html", subjects=subjects)

@app.route("/api/daily-goal")
def daily_goal():
    from services.achievements import get_daily_progress
    return jsonify({"count": get_daily_progress()})

@app.route("/api/subjects/<slug>/topics")
def topics_by_subject(slug):
    subject = Subject.query.filter_by(slug=slug).first_or_404()
    topics = Topic.query.filter_by(subject_id=subject.id).order_by(Topic.sort_order).all()
    data = []
    for t in topics:
        p = Progress.query.filter_by(topic_id=t.id).first()
        data.append({
            "id": t.id,
            "unit": t.unit,
            "title": t.title,
            "difficulty": p.current_difficulty if p else 1,
        })
    return jsonify(data)

@app.route("/oyunlar")
def games_home():
    return render_template("games_home.html")


@app.route("/istatistik")
def stats_page():
    subjects = Subject.query.order_by(Subject.sort_order).all()
    
    total_correct = 0
    total_wrong = 0
    subject_stats = []
    topic_details = {}
    
    for subject in subjects:
        s_correct = 0
        s_wrong = 0
        s_topics = []
        
        for t in Topic.query.filter_by(subject_id=subject.id).order_by(Topic.sort_order).all():
            p = Progress.query.filter_by(topic_id=t.id).first()
            correct = p.total_correct if p else 0
            wrong = p.total_wrong if p else 0
            difficulty = p.current_difficulty if p else 1
            
            s_correct += correct
            s_wrong += wrong
            total_correct += correct
            total_wrong += wrong
            
            s_topics.append({
                "title": t.title,
                "unit": t.unit,
                "difficulty": difficulty,
                "correct": correct,
                "wrong": wrong,
            })
        
        subject_stats.append({
            "name": subject.name,
            "slug": subject.slug,
            "correct": s_correct,
            "wrong": s_wrong,
        })
        topic_details[subject.slug] = s_topics
    
    total_answered = total_correct + total_wrong
    success_rate = round((total_correct / total_answered) * 100) if total_answered > 0 else 0
    
    # Ders bazında en yüksek doğru sayısını bul (grafik ölçeklemesi için)
    max_subject_correct = max([s["correct"] for s in subject_stats] + [1])
    
    return render_template(
        "stats.html",
        subject_stats=subject_stats,
        topic_details=topic_details,
        total_correct=total_correct,
        total_wrong=total_wrong,
        total_answered=total_answered,
        success_rate=success_rate,
        max_subject_correct=max_subject_correct,
    )


# 5. ÇALIŞTIRMA
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)

@app.route('/manifest.json')
def serve_manifest():
    manifest_data = """{
  "name": "Öğrenme Arkadaşım",
  "short_name": "Öğrenme",
  "description": "3. Sınıf Ders ve Oyun Uygulaması",
  "start_url": "/",
  "display": "standalone",
  "background_color": "#f5f7fb",
  "theme_color": "#4f46e5",
  "orientation": "portrait"
}"""
    return Response(manifest_data, mimetype='application/json')

@app.route('/service-worker.js')
def serve_sw():
    sw_data = """const CACHE_NAME = 'ogrenme-v1';
const ASSETS = ['/', '/static/style.css'];

self.addEventListener('install', (e) => {
  e.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(ASSETS))
  );
});

self.addEventListener('fetch', (e) => {
  e.respondWith(
    caches.match(e.request).then((response) => response || fetch(e.request))
  );
});"""
    return Response(sw_data, mimetype='application/javascript')
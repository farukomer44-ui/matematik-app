import json
import random
from flask import Blueprint, render_template, request, jsonify, abort
from models import db, Topic, Question
from services.generator import generate_question
from services.progress import get_or_create_progress, update_progress

practice_bp = Blueprint("practice", __name__)


@practice_bp.route("/practice/<int:topic_id>")
def practice_page(topic_id):
    topic = Topic.query.get_or_404(topic_id)
    return render_template("practice.html", topic=topic)


@practice_bp.route("/api/practice/<int:topic_id>/question")
def next_question(topic_id):
    topic = Topic.query.get_or_404(topic_id)
    p = get_or_create_progress(topic.id)

    # Dinamik konu → üret
    if topic.question_mode == "dynamic":
        try:
            q = generate_question(topic, p.current_difficulty)
        except ValueError:
            abort(400, description="Bu konu için üretici tanımlı değil.")
        return jsonify({
            "qtype": q["qtype"],
            "content": json.loads(q["content"]),
            "difficulty": p.current_difficulty,
        })

    # Havuzdan seçim
    candidates = Question.query.filter_by(topic_id=topic.id).all()
    if not candidates:
        abort(404, description="Bu konu için henüz soru eklenmemiş.")

    # İstemciden gelen, bu oturumda daha önce sorulan soru ID'leri
    seen_ids = request.args.get("seen", "")
    seen_id_list = [int(x) for x in seen_ids.split(",") if x.isdigit()]

    # Daha önce sorulmamış soruları filtrele
    unseen = [q for q in candidates if q.id not in seen_id_list]
    
    # Eğer tüm sorular tükendiyse (havuz çok küçükse), baştan başla
    if not unseen:
        unseen = candidates

    # Mevcut seviyeye en yakın soruları önceliklendir
    unseen.sort(key=lambda q: abs(q.difficulty - p.current_difficulty))
    
    # En yakın 5 soru arasından rastgele seç
    top = unseen[:max(1, min(5, len(unseen)))]
    q = random.choice(top)

    return jsonify({
        "question_id": q.id,
        "qtype": q.qtype,
        "content": json.loads(q.content),
        "difficulty": q.difficulty,
    })


@practice_bp.route("/api/practice/<int:topic_id>/answer", methods=["POST"])
def check_answer(topic_id):
    topic = Topic.query.get_or_404(topic_id)
    data = request.get_json() or {}
    given = str(data.get("answer", "")).strip()

    if topic.question_mode == "dynamic":
        try:
            a = int(data["a"]); b = int(data["b"])
        except (KeyError, ValueError):
            abort(400, description="Eksik parametre.")
        correct = str(a + b)
    else:
        question_id = data.get("question_id")
        q = Question.query.get_or_404(question_id)
        correct = q.correct_answer

    is_correct = (given == correct)
    p = update_progress(topic.id, is_correct)

    is_correct = (given == correct)
    p = update_progress(topic.id, is_correct)
    
    # Rozet kontrolü
    from services.achievements import check_new_badges
    new_badges = check_new_badges()

    return jsonify({
        "correct": is_correct,
        "correct_answer": correct,
        "difficulty": p.current_difficulty,
        "correct_streak": p.correct_streak,
        "wrong_streak": p.wrong_streak,
        "new_badges": new_badges,   # <-- YENİ
    })
@practice_bp.route("/api/practice/<int:topic_id>/session-end", methods=["POST"])
def session_end(topic_id):
    from models import Session
    from datetime import datetime
    from services.achievements import check_new_badges
    
    topic = Topic.query.get_or_404(topic_id)
    data = request.get_json() or {}
    
    correct = int(data.get("correct", 0))
    wrong = int(data.get("wrong", 0))
    
    session = Session(
        started_at=datetime.utcnow(),
        ended_at=datetime.utcnow(),
        score=correct * 10,  # basit puanlama
        questions_answered=correct + wrong,
        correct_count=correct,
        wrong_count=wrong,
    )
    db.session.add(session)
    db.session.commit()
    
    # Rozet kontrolü (test sonunda toplu)
    new_badges = check_new_badges()
    
    return jsonify({
        "saved": True,
        "session_id": session.id,
        "new_badges": new_badges,
    })
from datetime import datetime, timedelta
from models import db, Badge, UserBadge, Progress, Session, Subject, Topic

# Rozet kuralları: (code, name, description, icon, check_function)
def _total_correct():
    return db.session.query(db.func.sum(Progress.total_correct)).scalar() or 0

def _total_answered():
    c = db.session.query(db.func.sum(Progress.total_correct)).scalar() or 0
    w = db.session.query(db.func.sum(Progress.total_wrong)).scalar() or 0
    return c + w

def _total_correct_in_subject(slug):
    subject = Subject.query.filter_by(slug=slug).first()
    if not subject:
        return 0
    total = 0
    for t in Topic.query.filter_by(subject_id=subject.id).all():
        p = Progress.query.filter_by(topic_id=t.id).first()
        if p:
            total += p.total_correct
    return total

def _max_difficulty_any():
    return db.session.query(db.func.max(Progress.current_difficulty)).scalar() or 1

def _perfectionist():
    # Herhangi bir konuda en az 20 doğru, 0 yanlış
    return Progress.query.filter(Progress.total_correct >= 20, Progress.total_wrong == 0).count() > 0


BADGE_RULES = [
    # (code, name, description, icon, check_fn)
    ("first_correct", "İlk Adım", "İlk doğru cevabını verdin!", "🌟", lambda: _total_correct() >= 1),
    ("ten_correct", "On Doğru", "10 doğru cevaba ulaştın!", "🏅", lambda: _total_correct() >= 10),
    ("fifty_correct", "Elli Doğru", "50 doğru cevaba ulaştın!", "🥈", lambda: _total_correct() >= 50),
    ("hundred_correct", "Yüz Doğru", "100 doğru cevaba ulaştın!", "🥇", lambda: _total_correct() >= 100),
    ("math_fan", "Matematik Sever", "Matematikte 25 doğru yaptın!", "🔢", lambda: _total_correct_in_subject("matematik") >= 25),
    ("turkce_fan", "Türkçe Sever", "Türkçede 25 doğru yaptın!", "📖", lambda: _total_correct_in_subject("turkce") >= 25),
    ("english_fan", "İngilizce Sever", "İngilizcede 25 doğru yaptın!", "🌍", lambda: _total_correct_in_subject("ingilizce") >= 25),
    ("level_3", "Seviye Atlayan", "Bir konuda 3. seviyeye ulaştın!", "🚀", lambda: _max_difficulty_any() >= 3),
    ("level_5", "Zirvede", "Bir konuda 5. seviyeye ulaştın!", "👑", lambda: _max_difficulty_any() >= 5),
    ("perfectionist", "Kusursuz", "Bir konuda 20 doğru, hiç yanlış yapmadın!", "💎", _perfectionist),
]


def seed_badges():
    """Rozet tablosunu başlangıç verileriyle doldurur. Idempotent."""
    for code, name, desc, icon, _ in BADGE_RULES:
        if not Badge.query.filter_by(code=code).first():
            db.session.add(Badge(code=code, name=name, description=desc, icon=icon))
    db.session.commit()


def check_new_badges():
    """Yeni kazanılan rozetleri döndürür ve kaydeder."""
    earned_codes = {ub.badge.code for ub in UserBadge.query.all()}
    newly_earned = []

    for code, name, desc, icon, check_fn in BADGE_RULES:
        if code in earned_codes:
            continue
        try:
            if check_fn():
                badge = Badge.query.filter_by(code=code).first()
                if badge:
                    db.session.add(UserBadge(badge_id=badge.id))
                    newly_earned.append({
                        "code": code,
                        "name": name,
                        "description": desc,
                        "icon": icon,
                    })
        except Exception:
            # tek bir rozet kuralı hata verirse diğerlerini etkilemesin
            pass

    if newly_earned:
        db.session.commit()
    return newly_earned


def get_daily_progress():
    """Bugün kaç soru çözüldüğünü döndürür (Session tablosundan)."""
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    total = db.session.query(db.func.sum(Session.questions_answered)).filter(
        Session.started_at >= today_start
    ).scalar()
    return int(total or 0)
from models import db, Progress

UP_THRESHOLD = 5
DOWN_THRESHOLD = 3
MAX_DIFFICULTY = 5
MIN_DIFFICULTY = 1


def get_or_create_progress(topic_id):
    p = Progress.query.filter_by(topic_id=topic_id).first()
    if p is None:
        p = Progress(topic_id=topic_id)
        db.session.add(p)
        db.session.commit()
    return p


def update_progress(topic_id, is_correct):
    p = get_or_create_progress(topic_id)

    if is_correct:
        p.total_correct += 1
        p.correct_streak += 1
        p.wrong_streak = 0
        if p.correct_streak >= UP_THRESHOLD and p.current_difficulty < MAX_DIFFICULTY:
            p.current_difficulty += 1
            p.correct_streak = 0
    else:
        p.total_wrong += 1
        p.wrong_streak += 1
        p.correct_streak = 0
        if p.wrong_streak >= DOWN_THRESHOLD and p.current_difficulty > MIN_DIFFICULTY:
            p.current_difficulty -= 1
            p.wrong_streak = 0

    db.session.commit()
    return p
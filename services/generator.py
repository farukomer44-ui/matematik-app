import random
import json


def _make_choices(correct, low, high):
    """Doğru cevap + 4 mantıklı çeldirici üretir, karıştırıp döndürür."""
    choices = {correct}
    # çeldiricileri doğru cevaba yakın aralıktan seç (çok uzak/absürt olmasın)
    span = max(3, int(correct * 0.2)) if correct > 9 else 3
    attempts = 0
    while len(choices) < 5 and attempts < 100:
        delta = random.randint(1, max(2, span))
        candidate = correct + random.choice([-1, 1]) * delta
        if low <= candidate <= high and candidate != correct:
            choices.add(candidate)
        attempts += 1
    # hâlâ 5'e ulaşmadıysa ardışık sayılarla tamamla
    offset = 1
    while len(choices) < 5:
        for cand in (correct - offset, correct + offset):
            if cand >= low and cand != correct:
                choices.add(cand)
            if len(choices) == 5:
                break
        offset += 1
    choices = list(choices)
    random.shuffle(choices)
    return choices


def generate_addition(difficulty):
    if difficulty <= 1:
        a, b = random.randint(1, 9), random.randint(1, 9)
    elif difficulty == 2:
        a, b = random.randint(10, 49), random.randint(1, 9)
    elif difficulty == 3:
        a, b = random.randint(10, 99), random.randint(10, 99)
    elif difficulty == 4:
        a, b = random.randint(100, 499), random.randint(10, 99)
    else:
        a, b = random.randint(100, 999), random.randint(100, 999)

    correct = a + b
    low, high = max(0, correct - 50), correct + 50
    choices = _make_choices(correct, low, high)

    return {
        "qtype": "multiple_choice",
        "content": json.dumps({
            "text": f"{a} + {b} = ?",
            "a": a,
            "b": b,
            "choices": choices,
        }),
        "correct_answer": str(correct),
        "hint": f"{a} sayısına {b} ekle.",
    }


def generate_question(topic, difficulty):
    if topic.question_mode == "dynamic":
        if "toplama" in topic.title.lower():
            return generate_addition(difficulty)
        raise ValueError(f"Dinamik üretici yok: {topic.title}")
    return None
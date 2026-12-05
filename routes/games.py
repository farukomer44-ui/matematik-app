from flask import Blueprint, render_template, request, jsonify
import json
from sqlalchemy.sql.expression import func
from models import Problem
from services.math_generator import generate

games_bp = Blueprint("games", __name__, url_prefix="/oyunlar")


@games_bp.route("/hafiza")
def memory():
    return render_template("game_memory.html")


@games_bp.route("/dogru-yanlis")
def true_false():
    return render_template("game_truefalse.html")


@games_bp.route("/balon")
def balloon():
    return render_template("game_balloon.html")


@games_bp.route("/4-islem")
def math4():
    return render_template("game_math4.html")


@games_bp.route("/4-islem/new", methods=["POST"])
def math4_new():
    data = request.get_json() or {}
    op = data.get("op", "addition")
    level = int(data.get("level", 1))
    if level < 1:
        level = 1
    if level > 3:
        level = 3

    question = generate(op, level)
    return jsonify(question)


@games_bp.route("/4-islem/check", methods=["POST"])
def math4_check():
    data = request.get_json() or {}
    op = data.get("op")
    given = data.get("given", {})

    # ---- TOPLAMA / ÇIKARMA ----
    if op in ("addition", "subtraction"):
        try:
            a = int(data["a"])
            b = int(data["b"])
        except (KeyError, ValueError):
            return jsonify({"error": "Eksik parametre"}), 400
        correct_total = a + b if op == "addition" else a - b
        correct_str = str(correct_total)
        correct_digits = [int(c) for c in correct_str]
        user_digits = given.get("result", [])
        if len(user_digits) < len(correct_digits) or any(d is None for d in user_digits):
            return jsonify({"status": "incomplete", "message": "Lütfen tüm sonuç kutucuklarını doldur."})
        per_digit_correct = [user_digits[i] == correct_digits[i] for i in range(len(correct_digits))]
        return jsonify({
            "status": "ok",
            "correct": all(per_digit_correct),
            "per_digit_correct": per_digit_correct,
            "correct_answer": correct_total,
        })

    # ---- ÇARPMA ----
    elif op == "multiplication":
        try:
            a = int(data["a"])
            b = int(data["b"])
        except (KeyError, ValueError):
            return jsonify({"error": "Eksik parametre"}), 400
        total = a * b
        b_ones = b % 10
        b_tens = b // 10
        partial1 = a * b_ones
        partial2 = a * b_tens * 10

        user_p1 = given.get("partial1", [])
        user_p2 = given.get("partial2", [])
        user_result = given.get("result", [])

        if any(d is None for d in user_p1 + user_p2 + user_result):
            return jsonify({"status": "incomplete", "message": "Lütfen tüm kutucukları doldur."})

        # Her satırın sıfırsız (gerçek) basamakları
        # partial1: a * birler
        # partial2: (a * onlar) * 10 -> ama kullanıcı 10'suz kısmını yazar
        # Yani partial2 için doğru cevap, kullanıcının gireceği haliyle: (a * b_tens) 
        # çünkü ×10'daki sıfır sağda boş bırakılıyor
        p1_val = a * b_ones
        p2_val = a * b_tens

        def compare_tail(user, correct_int):
            c_str = str(correct_int)
            c_digits = [int(c) for c in c_str]
            if len(user) != len(c_digits):
                return [False] * len(user)
            return [user[i] == c_digits[i] for i in range(len(c_digits))]

        p1_arr = compare_tail(user_p1, p1_val)
        p2_arr = compare_tail(user_p2, p2_val)
        res_arr = compare_tail(user_result, total)

        is_correct = all(p1_arr) and all(p2_arr) and all(res_arr)
        return jsonify({
            "status": "ok",
            "correct": is_correct,
            "partial1_correct": p1_arr,
            "partial2_correct": p2_arr,
            "result_correct": res_arr,
            "correct_answer": total,
        })

    # ---- BÖLME ----
    elif op == "division":
        try:
            dividend = int(data["dividend"])
            divisor = int(data["divisor"])
        except (KeyError, ValueError):
            return jsonify({"error": "Eksik parametre"}), 400
        quotient = dividend // divisor
        remainder = dividend % divisor

        user_q = given.get("quotient", [])
        user_r = given.get("remainder", [])

        if any(d is None for d in user_q) or any(d is None for d in user_r):
            return jsonify({"status": "incomplete", "message": "Lütfen bölümü ve kalanı doldur."})

        q_correct = [int(c) for c in str(quotient)]
        r_correct = [int(c) for c in str(remainder)]

        def per_digit_div(user, correct):
            if len(user) < len(correct):
                return [False] * len(user)
            user_tail = user[-len(correct):]
            return [user_tail[i] == correct[i] for i in range(len(correct))]

        q_arr = per_digit_div(user_q, q_correct)
        r_arr = per_digit_div(user_r, r_correct)
        is_correct = all(q_arr) and all(r_arr)
        return jsonify({
            "status": "ok",
            "correct": is_correct,
            "quotient_correct": q_arr,
            "remainder_correct": r_arr,
            "correct_quotient": quotient,
            "correct_remainder": remainder,
        })

    return jsonify({"error": "Bilinmeyen işlem"}), 400

@games_bp.route("/problem")
def problem_game():
    return render_template("game_problem.html")


@games_bp.route("/problem/random")
def problem_random():
    # İsteğe bağlı seviye filtresi
    level = request.args.get("level", type=int)
    query = Problem.query
    if level:
        query = query.filter_by(level=level)
    # Rastgele sırala
    problem = query.order_by(func.random()).first()
    if not problem:
        return jsonify({"error": "Henüz problem eklenmemiş."}), 404
    return jsonify({
        "id": problem.id,
        "text": problem.text,
        "emoji": problem.emoji,
        "animation": problem.animation,
        "image_url": problem.image_url, # <-- YENİ
        "steps": json.loads(problem.steps),
    })
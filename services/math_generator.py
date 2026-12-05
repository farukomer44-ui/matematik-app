import random


def _digits(level):
    return {1: 2, 2: 3, 3: 4}.get(level, 2)


def _rand_by_digits(d):
    if d == 2:
        return random.randint(10, 99)
    if d == 3:
        return random.randint(100, 999)
    return random.randint(1000, 9999)


def _to_digits(n):
    """Sayıyı basamak listesine çevirir. Baştaki sıfır eklemez."""
    return [int(c) for c in str(n)]


def generate_addition(level):
    d = _digits(level)
    a = _rand_by_digits(d)
    b = _rand_by_digits(d)
    total = a + b

    result_len = len(str(total))
    a_digits = _to_digits(a)
    b_digits = _to_digits(b)
    result_digits = _to_digits(total)

    # Elde dizisi: result_len - 1 uzunluğunda
    # carries[i] = 1 → (i+1). basamağa soldan gelen elde var
    carries = [0] * max(0, result_len - 1)
    a_padded = [0] * (result_len - len(a_digits)) + a_digits
    b_padded = [0] * (result_len - len(b_digits)) + b_digits
    carry = 0
    for i in range(result_len - 1, -1, -1):
        s = a_padded[i] + b_padded[i] + carry
        if s >= 10:
            carry = 1
            if i - 1 >= 0:
                carries[i - 1] = 1
        else:
            carry = 0

    return {
        "op": "addition",
        "a": a, "b": b,
        "a_digits": a_digits,
        "b_digits": b_digits,
        "result_digits": result_digits,
        "carries": carries,
        "answer": total,
    }


def generate_subtraction(level):
    d = _digits(level)
    a = _rand_by_digits(d)
    b = _rand_by_digits(d)
    if b > a:
        a, b = b, a
    total = a - b

    result_len = len(str(a))
    a_digits = _to_digits(a)
    b_digits = _to_digits(b)
    result_digits = _to_digits(total)

    # Borç dizisi: result_len - 1 uzunluğunda
    # borrows[i] = 1 → (i+1). basamakta soldan borç alındı
    borrows = [0] * max(0, result_len - 1)
    a_padded = [0] * (result_len - len(a_digits)) + a_digits
    b_padded = [0] * (result_len - len(b_digits)) + b_digits
    a_copy = a_padded[:]
    for i in range(result_len - 1, -1, -1):
        if a_copy[i] < b_padded[i]:
            if i - 1 >= 0:
                borrows[i - 1] = 1
            j = i - 1
            while j >= 0 and a_copy[j] == 0:
                a_copy[j] = 9
                j -= 1
            if j >= 0:
                a_copy[j] -= 1
            a_copy[i] += 10
        a_copy[i] -= b_padded[i]

    return {
        "op": "subtraction",
        "a": a, "b": b,
        "a_digits": a_digits,
        "b_digits": b_digits,
        "result_digits": result_digits,
        "borrows": borrows,
        "answer": total,
    }

def generate_multiplication(level):
    """Klasik 3 satırlı çarpma: 2 haneli × 2 haneli (sev 1),
    3 haneli × 2 haneli (sev 2-3)."""
    if level == 1:
        a = random.randint(10, 99)
        b = random.randint(10, 99)
    else:
        a = random.randint(100, 999)
        b = random.randint(10, 99)

    total = a * b
    b_ones = b % 10
    b_tens = b // 10

    partial1 = a * b_ones           # birler basamağıyla çarpım
    partial2 = a * b_tens * 10      # onlar basamağıyla çarpım (sağa bir sıfır)

    return {
        "op": "multiplication",
        "a": a, "b": b,
        "a_digits": _to_digits(a),
        "b_digits": _to_digits(b),
        "b_ones": b_ones,
        "b_tens": b_tens,
        "partial1": partial1,
        "partial2": partial2,
        "partial1_digits": _to_digits(partial1),
        "partial2_digits": _to_digits(partial2),
        "result_digits": _to_digits(total),
        "answer": total,
    }


def generate_division(level):
    """Klasik uzun bölme: bölen tek basamak (2-9), bölünen seviyeye göre.
    Kalan 0 ile bölen-1 arası olabilir."""
    d = _digits(level)
    divisor = random.randint(2, 9)
    quotient = _rand_by_digits(d)
    remainder = random.randint(0, divisor - 1)
    dividend = divisor * quotient + remainder

    return {
        "op": "division",
        "dividend": dividend,
        "divisor": divisor,
        "quotient": quotient,
        "remainder": remainder,
        "dividend_digits": _to_digits(dividend),
        "quotient_digits": _to_digits(quotient),
        "answer": quotient,
    }


GENERATORS = {
    "addition": generate_addition,
    "subtraction": generate_subtraction,
    "multiplication": generate_multiplication,
    "division": generate_division,
}

def generate(op, level):
    if op not in GENERATORS:
        raise ValueError(f"Bilinmeyen işlem: {op}")
    return GENERATORS[op](level)
import os
import json
import uuid
import PyPDF2
import io
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from models import db, Subject, Topic, Question, Progress, Problem
from dotenv import load_dotenv

# Yeni Google GenAI kütüphanesi
from google import genai

load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


# ==========================================
# 1. SORU YÖNETİMİ (Alıştırmalar)
# ==========================================
@admin_bp.route("/")
def admin_home():
    subjects = Subject.query.order_by(Subject.sort_order).all()
    questions = db.session.query(Question, Topic, Subject)\
        .select_from(Question)\
        .join(Topic, Question.topic_id == Topic.id)\
        .join(Subject, Topic.subject_id == Subject.id)\
        .order_by(Question.id.desc()).limit(50).all()
    
    return render_template("admin.html", subjects=subjects, questions=questions)


@admin_bp.route("/bulk-add", methods=["POST"])
def bulk_add():
    bulk_text = request.form.get("bulk_text", "").strip()
    subject_id = request.form.get("subject_id")

    if not bulk_text:
        flash("Metin alanı boş.", "error")
        return redirect(url_for("admin.admin_home"))

    if not subject_id:
        flash("Lütfen bir ders seçin.", "error")
        return redirect(url_for("admin.admin_home"))

    subject = Subject.query.get(int(subject_id))
    if not subject:
        flash("Seçilen ders bulunamadı.", "error")
        return redirect(url_for("admin.admin_home"))

    topic_map = {t.title: t.id for t in Topic.query.filter_by(subject_id=subject.id).all()}
    existing_question_texts = set()
    
    for q in Question.query.join(Topic).filter(Topic.subject_id == subject.id).all():
        try:
            q_data = json.loads(q.content)
            existing_question_texts.add(q_data.get("text", "").strip().lower())
        except Exception:
            pass

    lines = bulk_text.split("\n")
    added_count = 0
    skipped_duplicates = 0
    created_topics = []
    error_count = 0
    errors = []

    max_sort = db.session.query(db.func.max(Topic.sort_order)).filter_by(subject_id=subject.id).scalar() or 0

    for i, line in enumerate(lines, start=1):
        line = line.strip()
        if not line:
            continue

        parts = [p.strip() for p in line.split("|")]
        if len(parts) < 5:
            error_count += 1
            errors.append(f"Satır {i}: Eksik ayraç (|).")
            continue

        topic_title = parts[0]
        difficulty_str = parts[1]
        question_text = parts[2]
        correct_answer = parts[3]
        choices_str = parts[4]

        if question_text.strip().lower() in existing_question_texts:
            skipped_duplicates += 1
            continue

        if topic_title not in topic_map:
            new_topic = Topic(
                subject_id=subject.id,
                unit="Ek Konular",
                title=topic_title,
                sort_order=max_sort + len(created_topics) + 1,
                question_mode="pool",
            )
            db.session.add(new_topic)
            db.session.flush()
            db.session.add(Progress(topic_id=new_topic.id))
            topic_map[topic_title] = new_topic.id
            created_topics.append(topic_title)

        try:
            difficulty = int(difficulty_str)
            if not (1 <= difficulty <= 5):
                raise ValueError
        except ValueError:
            error_count += 1
            errors.append(f"Satır {i}: Zorluk 1-5 arası olmalı.")
            continue

        choices = [c.strip() for c in choices_str.split(",") if c.strip()]
        if len(choices) < 2:
            error_count += 1
            errors.append(f"Satır {i}: En az 2 şık gerekli.")
            continue
        if len(choices) > 6:
            choices = choices[:6]

        content = json.dumps({"text": question_text, "choices": choices})
        new_q = Question(
            topic_id=topic_map[topic_title],
            difficulty=difficulty,
            qtype="multiple_choice",
            content=content,
            correct_answer=correct_answer
        )
        db.session.add(new_q)
        existing_question_texts.add(question_text.strip().lower())
        added_count += 1

    db.session.commit()

    msg_parts = []
    if added_count > 0: msg_parts.append(f"{added_count} soru eklendi")
    if created_topics: msg_parts.append(f"{len(created_topics)} yeni konu: {', '.join(created_topics)}")
    if skipped_duplicates > 0: msg_parts.append(f"{skipped_duplicates} tekrar atlandı")
    if error_count > 0: msg_parts.append(f"{error_count} hata")

    if msg_parts: flash(" | ".join(msg_parts), "success" if added_count > 0 else "error")
    if errors: flash("Detay: " + " | ".join(errors[:5]), "error")

    return redirect(url_for("admin.admin_home"))


@admin_bp.route("/delete/<int:question_id>", methods=["POST"])
def delete_question(question_id):
    q = Question.query.get_or_404(question_id)
    db.session.delete(q)
    db.session.commit()
    flash("Soru silindi.", "success")
    return redirect(url_for("admin.admin_home"))


# ==========================================
# 2. PROBLEM YÖNETİMİ
# ==========================================
@admin_bp.route("/problems")
def admin_problems():
    problems = Problem.query.order_by(Problem.id.desc()).limit(50).all()
    return render_template("admin_problems.html", problems=problems)


@admin_bp.route("/problems/add", methods=["POST"])
def admin_add_problem():
    text = request.form.get("text", "").strip()
    emoji = request.form.get("emoji", "").strip()
    animation = request.form.get("animation", "").strip() or None
    level = int(request.form.get("level", 2))
    use_image = request.form.get("use_image") == "on"
    image_file = request.files.get("problem_image")

    image_url = None
    if use_image and image_file and image_file.filename != "":
        ext = image_file.filename.rsplit('.', 1)[1].lower()
        if ext not in ['png', 'jpg', 'jpeg', 'gif']:
            flash("Sadece resim dosyaları (png, jpg, jpeg, gif) yüklenebilir.", "error")
            return redirect(url_for("admin.admin_problems"))
        
        filename = f"prob_{uuid.uuid4().hex}.{ext}"
        upload_dir = os.path.join("static", "uploads")
        os.makedirs(upload_dir, exist_ok=True)
        filepath = os.path.join(upload_dir, filename)
        image_file.save(filepath)
        image_url = f"/static/uploads/{filename}"

    steps = []
    i = 0
    while True:
        step_type = request.form.get(f"step_{i}_type")
        if not step_type:
            break
        
        question = request.form.get(f"step_{i}_question", "").strip()
        
        if step_type == "choice":
            choices = []
            for j in range(5):
                c = request.form.get(f"step_{i}_choice_{j}", "").strip()
                if c:
                    choices.append(c)
            correct = request.form.get(f"step_{i}_correct", "").strip()
            
            if not question or not choices or not correct:
                flash(f"Adım {i+1}: Lütfen tüm alanları doldurun.", "error")
                return redirect(url_for("admin.admin_problems"))
            
            steps.append({
                "question": question,
                "choices": choices,
                "correct": correct
            })
        elif step_type == "operation":
            operation = request.form.get(f"step_{i}_operation", "").strip()
            expr = request.form.get(f"step_{i}_expr", "").strip()
            answer = request.form.get(f"step_{i}_answer", "").strip()
            
            if not question or not operation or not expr or not answer:
                flash(f"Adım {i+1}: Lütfen tüm alanları doldurun.", "error")
                return redirect(url_for("admin.admin_problems"))
            
            try:
                answer_int = int(answer)
            except ValueError:
                flash(f"Adım {i+1}: Sonuç bir sayı olmalı.", "error")
                return redirect(url_for("admin.admin_problems"))
            
            steps.append({
                "question": question,
                "operation": operation,
                "expr": expr,
                "answer": answer_int
            })
        i += 1

    if not steps:
        flash("En az bir adım eklemelisiniz.", "error")
        return redirect(url_for("admin.admin_problems"))

    correct_answer = str(steps[-1].get("answer", steps[-1].get("correct", "")))
    
    problem = Problem(
        level=level, text=text, emoji=emoji, animation=animation,
        image_url=image_url,
        steps=json.dumps(steps), correct_answer=correct_answer
    )
    db.session.add(problem)
    db.session.commit()
    
    flash("Problem eklendi.", "success")
    return redirect(url_for("admin.admin_problems"))


@admin_bp.route("/problems/delete/<int:problem_id>", methods=["POST"])
def admin_delete_problem(problem_id):
    p = Problem.query.get_or_404(problem_id)
    db.session.delete(p)
    db.session.commit()
    flash("Problem silindi.", "success")
    return redirect(url_for("admin.admin_problems"))


# ==========================================
# 3. YAPAY ZEKA (AI) ENTEGRASYONU
# ==========================================
@admin_bp.route("/problems/ai-generate", methods=["POST"])
def admin_ai_generate():
    if not API_KEY:
        return jsonify({"error": "API anahtarı bulunamadı. .env dosyasını kontrol edin."}), 500

    prompt_text = request.form.get("prompt_text", "").strip()
    image_file = request.files.get("image_file")
    
    if not prompt_text and not image_file:
        return jsonify({"error": "Lütfen bir metin yazın veya fotoğraf yükleyin."}), 400

    system_prompt = """
    Sen 3. sınıf matematik müfredatına hakim bir öğretmensin. 
    Sana verilen matematik problemini analiz et ve çözümü adım adım oluştur.
    SADECE aşağıdaki JSON formatında yanıt ver, başka hiçbir açıklama yazma (kod bloğu işaretleri ```json dahil etme, direkt süslü parantez ile başla):
    {
      "text": "Problemin metni",
      "emoji": "Probleme uygun bir emoji (örn: 🍎, 🐦, 🚗) veya boş string",
      "level": 2,
      "steps": [
        {
          "question": "İlk olarak ne bulmalıyız?",
          "choices": ["Seçenek 1", "Seçenek 2", "Seçenek 3"],
          "correct": "Doğru şık"
        },
        {
          "question": "Hangi işlemi yapacağız?",
          "operation": "multiplication", 
          "expr": "8 × 6",
          "answer": 48
        }
      ]
    }
    Not: "operation" alanı sadece "addition", "subtraction", "multiplication" veya "division" olabilir.
    Son adımın "answer" değeri nihai cevaptır.
    """

    try:
        client = genai.Client(api_key=API_KEY)
        contents = [system_prompt]
        
        if image_file:
            import PIL.Image
            img = PIL.Image.open(image_file)
            contents.append(img)
            if prompt_text:
                contents.append(prompt_text)
        else:
            contents.append(prompt_text)

        response = client.models.generate_content(
            model='gemini-3.5-flash-lite',
            contents=contents,
        )
        
        text_response = response.text.strip()

        if text_response.startswith("```json"): text_response = text_response[7:]
        if text_response.startswith("```"): text_response = text_response[3:]
        if text_response.endswith("```"): text_response = text_response[:-3]
        text_response = text_response.strip()

        parsed_data = json.loads(text_response)
        return jsonify({"success": True, "data": parsed_data})

    except Exception as e:
        return jsonify({"error": f"Yapay zeka hatası: {str(e)}"}), 500


@admin_bp.route("/problems/ai-bulk-generate", methods=["POST"])
def admin_ai_bulk_generate():
    if not API_KEY:
        return jsonify({"error": "API anahtarı bulunamadı."}), 500

    pdf_file = request.files.get("pdf_file")
    subject = request.form.get("subject", "matematik")

    if not pdf_file:
        return jsonify({"error": "PDF dosyası seçilmedi."}), 400

    try:
        client = genai.Client(api_key=API_KEY)
        
        # PDF'i geçici olarak kaydet ve yükle
        temp_path = f"temp_{os.urandom(8).hex()}.pdf"
        pdf_file.save(temp_path)
        uploaded_file = client.files.upload(file=temp_path)
        os.remove(temp_path)

        if subject == "matematik":
            prompt = """
            Sana verilen PDF dosyasındaki TÜM matematik sorularını analiz et. 
            KESİN KURAL: Bu PDF'te resim YOKTUR, sadece metin ve sayılar vardır. Hiçbir soruyu atlamayacaksın.
            Sadece işlem gerektiren soruları al (şıklı olanları atla).
            
            Yanıtı SADECE aşağıdaki JSON formatında döndür:
            {
              "questions": [
                {
                  "text": "Sorunun tam metni",
                  "level": 2,
                  "correct_answer": "Doğru cevap (sadece sayı)",
                  "steps": [{"question": "Sonucu yazın:", "answer": "Doğru cevap", "is_direct_input": true}]
                }
              ],
              "skipped_count": 0
            }
            """
        else:
            prompt = """
            Sana verilen PDF dosyasındaki TÜM sözel ders sorularını (Türkçe, Hayat Bilgisi vb.) analiz et. 
            KESİN KURAL: Bu PDF'te resim YOKTUR. A), B), C), D) gibi ifadeler ŞIKTIR, bunları resim sanıp atlamayacaksın. PDF'teki TÜM soruları eksiksiz çıkaracaksın.
            Şıkları mutlaka bir liste (array) olarak ver. A), B), C) harflerini şıkkın metnine dahil etme. Sadece şıkkın kendi metnini yaz.
            
            DİKKAT: Oluşturacağın JSON'da son elemandan sonra ASLA virgül bırakma. Geçerli bir JSON formatı kullan.
            
            Yanıtı SADECE aşağıdaki JSON formatında döndür:
            {
              "questions": [
                {
                  "text": "Sorunun tam metni",
                  "level": 2,
                  "correct_answer": "Doğru şıkkın tam metni",
                  "choices": ["1. şıkkın metni", "2. şıkkın metni", "3. şıkkın metni", "4. şıkkın metni"]
                }
              ],
              "skipped_count": 0
            }
            """

        # İsteği tek seferde tüm PDF için at
        response = client.models.generate_content(
            model='gemini-3.5-flash-lite',
            contents=[prompt, uploaded_file],
        )
        
        text_response = response.text.strip()
        
        response = client.models.generate_content(
            model='gemini-3.5-flash-lite',
            contents=[prompt, uploaded_file],
        )
        
        text_response = response.text.strip()

        # JSON Temizliği
        if text_response.startswith("```json"): text_response = text_response[7:]
        if text_response.startswith("```"): text_response = text_response[3:]
        if text_response.endswith("```"): text_response = text_response[:-3]
        text_response = text_response.strip()

        # YENİ: Yapay zekanın bıraktığı fazladan virgülleri temizle (Trailing comma fix)
        import re
        text_response = re.sub(r',\s*]', ']', text_response) # Dizi sonundaki virgülleri sil
        text_response = re.sub(r',\s*}', '}', text_response) # Nesne sonundaki virgülleri sil

        parsed_data = json.loads(text_response)
        
        # Her soruya subject bilgisini ekle
        for q in parsed_data.get("questions", []):
            q["subject"] = subject
            
        return jsonify({"success": True, "data": parsed_data})

    except Exception as e:
        import traceback
        traceback.print_exc() # Terminale hatayı yazdır
        return jsonify({"error": f"Yapay zeka hatası: {str(e)}"}), 500

@admin_bp.route("/problems/bulk-save", methods=["POST"])
def admin_bulk_save_problems():
    data = request.get_json() or {}
    questions = data.get("questions", [])
    
    if not questions:
        return jsonify({"success": False, "error": "Kaydedilecek soru yok."}), 400

    count = 0
    for q in questions:
        # PDF'ten gelen sorular için tek adımlı yapı
        steps = [
            {
                "question": "Doğru cevabı yazın:",
                "answer": q["correct_answer"],
                "is_direct_input": True
            }
        ]
        
        problem = Problem(
            level=q.get("level", 2),
            text=q["text"],
            emoji=q.get("emoji"),
            image_url=None,
            steps=json.dumps(steps),
            correct_answer=q["correct_answer"]
        )
        db.session.add(problem)
        count += 1

    db.session.commit()
    return jsonify({"success": True, "count": count})
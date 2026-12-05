import json
from models import db, Subject, Topic, Question, Progress, Problem

# --- TÜM DERSLER VE SORULAR ---
DATA = {
    "Matematik": {
        "slug": "matematik",
        "topics": {
            "Doğal Sayılar": [
                ("Aşağıdaki sayılardan hangisi üç yüz altı olarak okunur?", 1, "306", ["306", "360", "603", "36"]),
                ("Dört yüz on beş sayısının rakamla yazılışı hangisidir?", 2, "415", ["415", "451", "405", "514"]),
                ("782 sayısında 8'in basamak değeri kaçtır?", 3, "80", ["80", "800", "8", "82"]),
                ("Aşağıdaki sayılardan en büyüğü hangisidir?", 2, "987", ["987", "879", "978", "798"]),
                ("3'er ileri sayarken 21'den sonra hangi sayı gelir?", 1, "24", ["24", "22", "25", "23"]),
            ],
            "Toplama ve Çıkarma": [
                ("148 + 235 işleminin sonucu kaçtır?", 2, "383", ["383", "373", "483", "393"]),
                ("500 - 245 işleminin sonucu kaçtır?", 3, "255", ["255", "265", "355", "245"]),
                ("Bir çiftçi bahçeden 126 elma, 84 armut topladı. Toplam kaç meyve toplamıştır?", 2, "210", ["210", "200", "202", "220"]),
                ("Bir otobüste 45 kişi vardı. Durakta 18 kişi indi. Otobüste kaç kişi kalmıştır?", 2, "27", ["27", "17", "37", "23"]),
            ],
            "Çarpma ve Bölme": [
                ("6 x 7 işleminin sonucu kaçtır?", 1, "42", ["42", "36", "48", "54"]),
                ("8 x 9 işleminin sonucu kaçtır?", 2, "72", ["72", "63", "81", "64"]),
                ("35 ÷ 5 işleminin sonucu kaçtır?", 2, "7", ["7", "6", "8", "5"]),
                ("Bir kutuda 12 kalem var. 4 kutuda toplam kaç kalem vardır?", 3, "48", ["48", "36", "24", "16"]),
            ],
        },
    },
    "Türkçe": {
        "slug": "turkce",
        "topics": {
            "Eş Anlamlı ve Zıt Anlamlı Kelimeler": [
                ("'Öğretmen' kelimesinin eş anlamlısı hangisidir?", 1, "Muallim", ["Muallim", "Doktor", "Öğrenci", "Müdür"]),
                ("'Cimri' kelimesinin zıt anlamlısı hangisidir?", 2, "Cömert", ["Cömert", "Pintilik", "Fakir", "Zengin"]),
                ("'Güzel' kelimesinin zıt anlamlısı hangisidir?", 1, "Çirkin", ["Çirkin", "Hoş", "Şirin", "Tatlı"]),
                ("'Hekim' kelimesinin eş anlamlısı hangisidir?", 2, "Doktor", ["Doktor", "Eczacı", "Hemşire", "Hasta"]),
            ],
            "Noktalama İşaretleri": [
                ("Cümle sonuna hangi işaret konur?", 1, "Nokta (.)", ["Nokta (.)", "Virgül (,)", "Soru İşareti (?)", "Ünlem (!)"]),
                ("'Nereye gidiyorsun' cümlesinin sonuna hangi işaret gelmelidir?", 2, "Soru İşareti (?)", ["Soru İşareti (?)", "Nokta (.)", "Ünlem (!)", "Virgül (,)"]),
                ("'Ey Türk Gençliği' ifadesinin sonuna hangi işaret gelir?", 3, "Ünlem (!)", ["Ünlem (!)", "Nokta (.)", "Soru İşareti (?)", "Virgül (,)"]),
            ],
            "Okuma Anlama": [
                ("'Ali her sabah okula gitmeden önce kahvaltı yapar.' Ali ne zaman kahvaltı yapar?", 1, "Her sabah", ["Her sabah", "Akşam", "Öğlen", "Gece"]),
                ("'Ayşe kırmızı bir elma yedi.' Ayşe ne yedi?", 1, "Elma", ["Elma", "Armut", "Muz", "Kiraz"]),
                ("'Yağmur yağdığı için dışarı çıkamadık.' Neden dışarı çıkamadık?", 2, "Yağmur yağdığı için", ["Yağmur yağdığı için", "Hava sıcak olduğu için", "Kar yağdığı için", "Geç olduğu için"]),
            ],
        },
    },
    "İngilizce": {
        "slug": "ingilizce",
        "topics": {
            "Sayılar (Numbers)": [
                ("'Five' sayısının Türkçe karşılığı nedir?", 1, "Beş", ["Beş", "Dört", "Altı", "Yedi"]),
                ("'Eight' sayısının Türkçe karşılığı nedir?", 1, "Sekiz", ["Sekiz", "Dokuz", "On", "Yedi"]),
                ("10 sayısının İngilizce yazılışı hangisidir?", 2, "Ten", ["Ten", "Teen", "Twenty", "Tin"]),
            ],
            "Renkler (Colors)": [
                ("'Red' renginin Türkçe karşılığı nedir?", 1, "Kırmızı", ["Kırmızı", "Mavi", "Yeşil", "Sarı"]),
                ("'Blue' renginin Türkçe karşılığı nedir?", 1, "Mavi", ["Mavi", "Kırmızı", "Yeşil", "Beyaz"]),
                ("Yeşil renginin İngilizce karşılığı hangisidir?", 2, "Green", ["Green", "Grey", "Blue", "Red"]),
            ],
            "Hayvanlar (Animals)": [
                ("'Cat' hayvanının Türkçe karşılığı nedir?", 1, "Kedi", ["Kedi", "Köpek", "Kuş", "Balık"]),
                ("'Dog' hayvanının Türkçe karşılığı nedir?", 1, "Köpek", ["Köpek", "Kedi", "At", "İnek"]),
                ("Balık hayvanının İngilizce karşılığı hangisidir?", 2, "Fish", ["Fish", "Bird", "Cat", "Dog"]),
            ],
        },
    },
}

# --- PROBLEM USTASI İÇİN SORULAR ---
PROBLEMS = [
    {
        "text": "Bir kutuda 8 kalem var. 6 kutu kalem aldık. Bunlardan 7 tanesini arkadaşıma verdim. Kaç kalemim kaldı?",
        "level": 3,
        "emoji": "✏️",
        "steps": [
            {"question": "İlk olarak ne bulmalıyız?", "choices": ["Toplam kalem sayısı", "Kalan kalem sayısı", "Verilen kalem sayısı"], "correct": "Toplam kalem sayısı"},
            {"question": "Toplam kalemi bulmak için hangi işlemi yapmalıyız?", "operation": "multiplication", "expr": "8 × 6", "answer": 48},
            {"question": "Şimdi kalan kalemi bulmak için hangi işlemi yapmalıyız?", "operation": "subtraction", "expr": "48 − 7", "answer": 41}
        ]
    },
    {
        "text": "Bir sınıfta 32 öğrenci var. Öğretmen onları 4'erli gruplara ayırdı. Her gruba 3 kitap dağıtıldı. Toplam kaç kitap dağıtıldı?",
        "level": 3,
        "emoji": "📚",
        "steps": [
            {"question": "İlk olarak ne bulmalıyız?", "choices": ["Grup sayısı", "Toplam kitap sayısı", "Her gruptaki öğrenci sayısı"], "correct": "Grup sayısı"},
            {"question": "Grup sayısını bulmak için hangi işlem?", "operation": "division", "expr": "32 ÷ 4", "answer": 8},
            {"question": "Toplam kitap sayısını bulmak için hangi işlem?", "operation": "multiplication", "expr": "8 × 3", "answer": 24}
        ]
    },
    {
        "text": "Bir çiftçi 120 yumurta topladı. Yumurtaların 24'ü kırıldı. Kalan yumurtaları 8'erli kolilere koydu. Her koliyi 15 TL'den sattı. Toplam kaç TL kazandı?",
        "level": 4,
        "emoji": "🥚",
        "steps": [
            {"question": "İlk olarak ne bulmalıyız?", "choices": ["Kırılmayan yumurta sayısı", "Toplam koli sayısı", "Toplam kazanç"], "correct": "Kırılmayan yumurta sayısı"},
            {"question": "Kırılmayan yumurtaları bulmak için hangi işlem?", "operation": "subtraction", "expr": "120 − 24", "answer": 96},
            {"question": "Kaç koli olduğunu bulmak için hangi işlem?", "operation": "division", "expr": "96 ÷ 8", "answer": 12},
            {"question": "Toplam kazancı bulmak için hangi işlem?", "operation": "multiplication", "expr": "12 × 15", "answer": 180}
        ]
    },
    {
        "text": "Bir ağaçta 45 kuş var. Bunlardan 12'si uçtu, 5'i geri geldi. Ağaçta kaç kuş kaldı?",
        "level": 2,
        "emoji": "🐦",
        "steps": [
            {"question": "İlk olarak ne bulmalıyız?", "choices": ["Kalan kuş sayısı", "Uçan kuş sayısı", "Geri gelen kuş sayısı"], "correct": "Kalan kuş sayısı"},
            {"question": "Ağaçta kaç kuş kaldı?", "operation": "subtraction", "expr": "45 − 12 + 5", "answer": 38}
        ]
    }
]


def run():
    from app import app
    with app.app_context():
        print("Veritabanı temizleniyor...")
        Progress.query.delete()
        Question.query.delete()
        Topic.query.delete()
        Subject.query.delete()
        Problem.query.delete() # Problemleri de temizle
        db.session.commit()

        print("Dersler ve sorular ekleniyor...")
        for subject_name, data in DATA.items():
            subject = Subject(name=subject_name, slug=data["slug"], sort_order=1)
            db.session.add(subject)
            db.session.flush()

            for topic_title, questions in data["topics"].items():
                topic = Topic(
                    subject_id=subject.id,
                    unit="Genel",
                    title=topic_title,
                    sort_order=1,
                    question_mode="pool"
                )
                db.session.add(topic)
                db.session.flush()
                db.session.add(Progress(topic_id=topic.id))

                for q_text, q_diff, q_answer, q_choices in questions:
                    content = json.dumps({"text": q_text, "choices": q_choices})
                    new_q = Question(
                        topic_id=topic.id,
                        difficulty=q_diff,
                        qtype="multiple_choice",
                        content=content,
                        correct_answer=q_answer
                    )
                    db.session.add(new_q)

        print("Problem Ustası soruları ekleniyor...")
        for p in PROBLEMS:
            correct_answer = str(p["steps"][-1].get("answer", p["steps"][-1].get("correct", "")))
            new_problem = Problem(
                subject="matematik",
                level=p["level"],
                text=p["text"],
                emoji=p["emoji"],
                steps=json.dumps(p["steps"]),
                correct_answer=correct_answer
            )
            db.session.add(new_problem)

        db.session.commit()
        print("Tüm dersler, sorular ve problemler başarıyla yüklendi!")


def seed_all():
    from app import app
    from models import Subject
    with app.app_context():
        if Subject.query.count() == 0:
            run()
            print("Veritabanı otomatik olarak dolduruldu.")
        else:
            print("Veritabanı zaten dolu, seed atlanıyor.")

if __name__ == "__main__":
    seed_all()
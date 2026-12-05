from app import app
from models import db, Subject, Topic, Progress

# Her ders için konu listesi: (unit, title, question_mode)
SUBJECTS_DATA = {
    "Matematik": {
        "slug": "matematik",
        "sort_order": 1,
        "topics": [
            ("Doğal Sayılar", "3 basamaklı sayıları okuma/yazma", "pool"),
            ("Doğal Sayılar", "Basamak değeri", "pool"),
            ("Doğal Sayılar", "Sayıları karşılaştırma/sıralama", "pool"),
            ("Doğal Sayılar", "Ritmik sayma", "pool"),
            ("Toplama", "Eldesiz toplama", "dynamic"),
            ("Toplama", "Eldeli toplama", "dynamic"),
            ("Toplama", "Toplama problemleri", "pool"),
        ],
    },
    "Türkçe": {
        "slug": "turkce",
        "sort_order": 2,
        "topics": [
            ("Okuma Anlama", "Kısa metin okuma ve anlama", "pool"),
            ("Yazım Kuralları", "Noktalama işaretleri", "pool"),
            ("Dil Bilgisi", "İsim ve fiil ayırma", "pool"),
            ("Kelime Bilgisi", "Eş anlamlı ve zıt anlamlı kelimeler", "pool"),
            ("Alfabe", "Sözlük sıralaması", "pool"),
        ],
    },
    "İngilizce": {
        "slug": "ingilizce",
        "sort_order": 3,
        "topics": [
            ("Vocabulary", "Sayılar", "pool"),
            ("Vocabulary", "Renkler", "pool"),
            ("Vocabulary", "Hayvanlar", "pool"),
            ("Vocabulary", "Aile Üyeleri", "pool"),
            ("Vocabulary", "Meyve ve Sebzeler", "pool"),
        ],
    },
}


def run_seed():
    with app.app_context():
        # Verileri temizle
        Progress.query.delete()
        Topic.query.delete()
        Subject.query.delete()
        db.session.commit()

        total_topics = 0
        for subject_name, data in SUBJECTS_DATA.items():
            subject = Subject(
                name=subject_name,
                slug=data["slug"],
                sort_order=data["sort_order"],
            )
            db.session.add(subject)
            db.session.flush()

            for i, (unit, title, mode) in enumerate(data["topics"], start=1):
                topic = Topic(
                    subject_id=subject.id,
                    unit=unit,
                    title=title,
                    sort_order=i,
                    question_mode=mode,
                )
                db.session.add(topic)
                db.session.flush()
                db.session.add(Progress(topic_id=topic.id))
                total_topics += 1

        db.session.commit()
        print(f"Seed tamam. {len(SUBJECTS_DATA)} ders, {total_topics} konu eklendi.")


if __name__ == "__main__":
    run_seed()
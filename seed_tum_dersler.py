import json
from app import app
from models import db, Subject, Topic, Question, Progress

# --- TÜM DERSLER VE SORULAR ---
DATA = {
    "Matematik": {
        "slug": "matematik",
        "topics": {
            "Doğal Sayılar": [
                # (Soru metni, Zorluk (1-5), Doğru Cevap, Şıklar)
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


def run():
    with app.app_context():
        print("Veritabanı temizleniyor...")
        Progress.query.delete()
        Question.query.delete()
        Topic.query.delete()
        Subject.query.delete()
        db.session.commit()

        for subject_name, data in DATA.items():
            print(f"{subject_name} dersi ekleniyor...")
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

        db.session.commit()
        print("Tüm dersler ve sorular başarıyla yüklendi!")


if __name__ == "__main__":
# ... (üstteki PROBLEMS listesi ve run() fonksiyonu aynı kalacak) ...

# Dosyanın en altına eklenecek kısım:
def seed_all():
    """Uygulama başlarken çağrılacak fonksiyon."""
    with app.app_context():
        # Eğer veritabanında hiç ders yoksa seed et
        from models import Subject
        if Subject.query.count() == 0:
            run()
            print("Veritabanı otomatik olarak dolduruldu.")
        else:
            print("Veritabanı zaten dolu, seed atlanıyor.")

if __name__ == "__main__":
    seed_all()
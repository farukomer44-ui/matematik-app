import json
from app import app
from models import db, Topic, Question

# (topic_title, difficulty, text, choices, correct_answer)
POOL_QUESTIONS = [
    # --- 1. Konu: 3 basamaklı sayıları okuma/yazma ---
    ("3 basamaklı sayıları okuma/yazma", 1, "İki yüz kırk beş sayısı hangisidir?", ["245", "254", "425", "452", "524"], "245"),
    ("3 basamaklı sayıları okuma/yazma", 1, "Üç yüz altı sayısı hangisidir?", ["306", "360", "36", "630", "3006"], "306"),
    ("3 basamaklı sayıları okuma/yazma", 1, "Beş yüz on sayısı hangisidir?", ["510", "501", "150", "51", "5010"], "510"),
    ("3 basamaklı sayıları okuma/yazma", 2, "Yedi yüz sıfır iki sayısı hangisidir?", ["702", "720", "72", "7002", "207"], "702"),
    ("3 basamaklı sayıları okuma/yazma", 2, "Altı yüz on beş sayısı hangisidir?", ["615", "651", "605", "165", "6105"], "615"),
    ("3 basamaklı sayıları okuma/yazma", 3, "589 sayısının okunuşu hangisidir?", ["Beş yüz seksen dokuz", "Beş yüz otuz dokuz", "Beş yüz seksen", "Dokuz yüz seksen beş", "Beş yüz dokuz"], "Beş yüz seksen dokuz"),
    ("3 basamaklı sayıları okuma/yazma", 3, "902 sayısının okunuşu hangisidir?", ["Dokuz yüz iki", "Dokuz yüz yirmi", "Dokuz yüz", "İki yüz dokuz", "Dokuz yüz sıfır iki"], "Dokuz yüz iki"),
    ("3 basamaklı sayıları okuma/yazma", 4, "Dört yüz elli bir sayısının rakamla yazılışı hangisidir?", ["451", "415", "4501", "4051", "514"], "451"),
    ("3 basamaklı sayıları okuma/yazma", 4, "Sekiz yüz kırk üç sayısının rakamla yazılışı hangisidir?", ["843", "834", "8034", "483", "8403"], "843"),
    ("3 basamaklı sayıları okuma/yazma", 5, "Bir yüz beş sayısının rakamla yazılışı hangisidir?", ["105", "150", "15", "1005", "501"], "105"),

    # --- 2. Konu: Basamak değeri ---
    ("Basamak değeri", 1, "346 sayısında 6'nın basamak değeri kaçtır?", ["6", "60", "600", "36", "46"], "6"),
    ("Basamak değeri", 1, "159 sayısında 5'in basamak değeri kaçtır?", ["50", "5", "500", "95", "15"], "50"),
    ("Basamak değeri", 2, "472 sayısında 7'nin basamak değeri kaçtır?", ["70", "7", "700", "72", "47"], "70"),
    ("Basamak değeri", 2, "805 sayısında 8'in basamak değeri kaçtır?", ["800", "80", "8", "850", "805"], "800"),
    ("Basamak değeri", 2, "623 sayısında 2'nin basamak değeri kaçtır?", ["2", "20", "200", "23", "62"], "2"),
    ("Basamak değeri", 3, "İki basamaklı en büyük sayının onlar basamağındaki rakam kaçtır?", ["9", "8", "1", "0", "10"], "9"),
    ("Basamak değeri", 3, "Üç basamaklı en küçük sayının onlar basamağındaki rakam kaçtır?", ["0", "1", "9", "5", "2"], "0"),
    ("Basamak değeri", 4, "784 sayısında 7'nin basamak değeri kaçtır?", ["700", "70", "7", "784", "78"], "700"),
    ("Basamak değeri", 4, "236 sayısında 3'ün basamak değeri kaçtır?", ["30", "3", "300", "36", "23"], "30"),
    ("Basamak değeri", 5, "508 sayısında 0'ın basamak değeri kaçtır?", ["0", "5", "50", "8", "508"], "0"),

    # --- 3. Konu: Sayıları karşılaştırma/sıralama ---
    ("Sayıları karşılaştırma/sıralama", 1, "Hangisi daha büyüktür? 234 mü 243 mü?", ["243", "234", "Eşittir", "İkisi de aynı", "Bilinemez"], "243"),
    ("Sayıları karşılaştırma/sıralama", 1, "Hangisi daha küçüktür? 112 mi 121 mi?", ["112", "121", "Eşittir", "İkisi de aynı", "Bilinemez"], "112"),
    ("Sayıları karşılaştırma/sıralama", 2, "Aşağıdaki sayılardan en küçüğü hangisidir?", ["105", "150", "501", "510", "151"], "105"),
    ("Sayıları karşılaştırma/sıralama", 2, "Aşağıdaki sayılardan en küçüğü hangisidir?", ["320", "302", "230", "203", "301"], "203"),
    ("Sayıları karşılaştırma/sıralama", 3, "Aşağıdaki sayılardan en büyüğü hangisidir?", ["780", "708", "870", "807", "778"], "870"),
    ("Sayıları karşılaştırma/sıralama", 3, "Aşağıdaki sayılardan en büyüğü hangisidir?", ["442", "424", "244", "242", "440"], "442"),
    ("Sayıları karşılaştırma/sıralama", 4, "Hangisi 450'den büyüktür?", ["458", "440", "405", "450", "398"], "458"),
    ("Sayıları karşılaştırma/sıralama", 4, "Hangisi 600'den küçüktür?", ["599", "600", "601", "610", "699"], "599"),
    ("Sayıları karşılaştırma/sıralama", 5, "Aşağıdaki sayıları küçükten büyüğe sıraladığımızda ortadaki hangisidir? 210, 120, 201", ["201", "210", "120", "102", "211"], "201"),
    ("Sayıları karşılaştırma/sıralama", 5, "Aşağıdaki sayıları büyükten küçüğe sıraladığımızda ilk hangisi gelir? 305, 350, 503", ["503", "350", "305", "530", "500"], "503"),

    # --- 4. Konu: Ritmik sayma ---
    ("Ritmik sayma", 1, "2'şer ileri sayarken 8'den sonra hangi sayı gelir?", ["10", "9", "12", "6", "11"], "10"),
    ("Ritmik sayma", 1, "5'er ileri sayarken 15'ten sonra hangi sayı gelir?", ["20", "16", "25", "18", "21"], "20"),
    ("Ritmik sayma", 1, "10'ar ileri sayarken 10'dan sonra hangi sayı gelir?", ["20", "11", "15", "30", "25"], "20"),
    ("Ritmik sayma", 2, "10'ar ileri sayarken 40'tan sonra hangi sayı gelir?", ["50", "45", "60", "41", "55"], "50"),
    ("Ritmik sayma", 2, "5'er ileri sayarken 30'dan sonra hangi sayı gelir?", ["35", "31", "40", "36", "45"], "35"),
    ("Ritmik sayma", 3, "100'er ileri sayarken 300'den sonra hangi sayı gelir?", ["400", "350", "200", "310", "500"], "400"),
    ("Ritmik sayma", 3, "2'şer ileri sayarken 14'ten sonra hangi sayı gelir?", ["16", "15", "18", "17", "20"], "16"),
    ("Ritmik sayma", 4, "3'er geri sayarken 15'ten sonra hangi sayı gelir?", ["12", "13", "14", "18", "11"], "12"),
    ("Ritmik sayma", 4, "5'er geri sayarken 25'ten sonra hangi sayı gelir?", ["20", "24", "30", "15", "21"], "20"),
    ("Ritmik sayma", 5, "9'ar ileri sayarken 27'den sonra hangi sayı gelir?", ["36", "35", "30", "45", "33"], "36"),
    ("Ritmik sayma", 5, "4'er ileri sayarken 20'den sonra hangi sayı gelir?", ["24", "21", "28", "25", "32"], "24"),
]

def run():
    with app.app_context():
        topics = Topic.query.filter_by(unit="Doğal Sayılar").all()
        if not topics:
            print("HATA: 'Doğal Sayılar' konuları bulunamadı. Önce python seed.py çalıştırın.")
            return

        topic_map = {t.title: t.id for t in topics}

        # Mevcut havuz sorularını temizle
        for title, tid in topic_map.items():
            Question.query.filter_by(topic_id=tid).delete()
        db.session.commit()

        added_count = 0
        for title, diff, text, choices, correct in POOL_QUESTIONS:
            if title not in topic_map:
                print(f"UYARI: {title} konusu bulunamadı, atlanıyor.")
                continue
            
            content = json.dumps({"text": text, "choices": choices})
            
            q = Question(
                topic_id=topic_map[title],
                difficulty=diff,
                qtype="multiple_choice",
                content=content,
                correct_answer=correct
            )
            db.session.add(q)
            added_count += 1

        db.session.commit()
        print(f"Başarılı! {added_count} adet havuz sorusu eklendi.")

if __name__ == "__main__":
    run()
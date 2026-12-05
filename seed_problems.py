import json
from app import app
from models import db, Problem

SAMPLE_PROBLEMS = [
    {
        "level": 3,
        "text": "Bir kutuda 8 kalem var. 6 kutu kalem aldık. Bunlardan 7 tanesini arkadaşıma verdim. Kaç kalemim kaldı?",
        "emoji": "✏️",
        "animation": None,
        "steps": [
            {"question": "İlk olarak ne bulmalıyız?", 
             "choices": ["Toplam kalem sayısı", "Kalan kalem sayısı", "Verilen kalem sayısı"],
             "correct": "Toplam kalem sayısı"},
            {"question": "Toplam kalemi bulmak için hangi işlemi yapmalıyız?",
             "operation": "multiplication", "expr": "8 × 6", "answer": 48},
            {"question": "Şimdi kalan kalemi bulmak için hangi işlemi yapmalıyız?",
             "operation": "subtraction", "expr": "48 − 7", "answer": 41}
        ]
    },
    {
        "level": 3,
        "text": "Bir sınıfta 32 öğrenci var. Öğretmen onları 4'erli gruplara ayırdı. Her gruba 3 kitap dağıtıldı. Toplam kaç kitap dağıtıldı?",
        "emoji": "📚",
        "animation": None,
        "steps": [
            {"question": "İlk olarak ne bulmalıyız?",
             "choices": ["Grup sayısı", "Toplam kitap sayısı", "Her gruptaki öğrenci sayısı"],
             "correct": "Grup sayısı"},
            {"question": "Grup sayısını bulmak için hangi işlem?",
             "operation": "division", "expr": "32 ÷ 4", "answer": 8},
            {"question": "Toplam kitap sayısını bulmak için hangi işlem?",
             "operation": "multiplication", "expr": "8 × 3", "answer": 24}
        ]
    },
    {
        "level": 4,
        "text": "Bir çiftçi 120 yumurta topladı. Yumurtaların 24'ü kırıldı. Kalan yumurtaları 8'erli kolilere koydu. Her koliyi 15 TL'den sattı. Toplam kaç TL kazandı?",
        "emoji": "🥚",
        "animation": None,
        "steps": [
            {"question": "İlk olarak ne bulmalıyız?",
             "choices": ["Kırılmayan yumurta sayısı", "Toplam koli sayısı", "Toplam kazanç"],
             "correct": "Kırılmayan yumurta sayısı"},
            {"question": "Kırılmayan yumurtaları bulmak için hangi işlem?",
             "operation": "subtraction", "expr": "120 − 24", "answer": 96},
            {"question": "Kaç koli olduğunu bulmak için hangi işlem?",
             "operation": "division", "expr": "96 ÷ 8", "answer": 12},
            {"question": "Toplam kazancı bulmak için hangi işlem?",
             "operation": "multiplication", "expr": "12 × 15", "answer": 180}
        ]
    },
    {
        "level": 2,
        "text": "Bir ağaçta 45 kuş var. Bunlardan 12'si uçtu, 5'i geri geldi. Ağaçta kaç kuş kaldı?",
        "emoji": "🐦",
        "animation": "birds",
        "steps": [
            {"question": "İlk olarak ne bulmalıyız?",
             "choices": ["Kalan kuş sayısı", "Uçan kuş sayısı", "Geri gelen kuş sayısı"],
             "correct": "Kalan kuş sayısı"},
            {"question": "Ağaçta kaç kuş kaldı?",
             "operation": "subtraction", "expr": "45 − 12 + 5", "answer": 38}
        ]
    },
    {
        "level": 3,
        "text": "Bir otobüste 52 kişi var. İlk durakta 14 kişi indi, 9 kişi bindi. İkinci durakta 7 kişi indi. Son durumda otobüste kaç kişi var?",
        "emoji": "🚌",
        "animation": "cars",
        "steps": [
            {"question": "İlk olarak ne bulmalıyız?",
             "choices": ["İlk duraktan sonra kalan kişi sayısı", "Toplam kişi sayısı", "İnen kişi sayısı"],
             "correct": "İlk duraktan sonra kalan kişi sayısı"},
            {"question": "İlk duraktan sonra kaç kişi kaldı?",
             "operation": "subtraction", "expr": "52 − 14 + 9", "answer": 47},
            {"question": "İkinci duraktan sonra kaç kişi kaldı?",
             "operation": "subtraction", "expr": "47 − 7", "answer": 40}
        ]
    }
]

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

def run_seed():
    with app.app_context():
        # İsterseniz önce var olanları silin:
        Problem.query.delete()
        # Problemleri Ekle
        from models import Problem # Problem modelini import etmeyi unutmayın
        print("Problemler ekleniyor...")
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
        db.session.commit()

        for p in SAMPLE_PROBLEMS:
            prob = Problem(
                level=p["level"],
                text=p["text"],
                emoji=p["emoji"],
                animation=p["animation"],
                steps=json.dumps(p["steps"]),
                correct_answer=str(p["steps"][-1]["answer"])
            )
            db.session.add(prob)
        db.session.commit()
        print(f"Başarılı! {len(SAMPLE_PROBLEMS)} problem eklendi.")


if __name__ == "__main__":
    run_seed()
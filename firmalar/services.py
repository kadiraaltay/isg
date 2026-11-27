from datetime import date

TEHLIKE_SINIFI_CHOICES = [
    ("az_tehlikeli", "Az Tehlikeli"),
    ("tehlikeli", "Tehlikeli"),
    ("cok_tehlikeli", "Çok Tehlikeli"),
]

SURE_KURALLARI = {
    "risk_analizi": {
        "baslik": "Risk Analizi",
        "yil": {
            "az_tehlikeli": 6,
            "tehlikeli": 4,
            "cok_tehlikeli": 2,
        },
    },
    "acil_durum_plani": {
        "baslik": "Acil Durum Planı",
        "yil": {
            "az_tehlikeli": 6,
            "tehlikeli": 4,
            "cok_tehlikeli": 2,
        },
    },
    "isg_egitimleri": {
        "baslik": "İSG Eğitimleri",
        "yil": {
            "az_tehlikeli": 3,
            "tehlikeli": 2,
            "cok_tehlikeli": 1,
        },
    },
    "saglik_taramasi": {
        "baslik": "Sağlık Taraması",
        "yil": {
            "az_tehlikeli": 3,
            "tehlikeli": 2,
            "cok_tehlikeli": 1,
        },
    },
    "makine_periyodikleri": {
        "baslik": "Makine Periyodikleri",
        "yil": {
            "az_tehlikeli": 1,
            "tehlikeli": 1,
            "cok_tehlikeli": 1,
        },
    },
    "elektrik_periyodikleri": {
        "baslik": "Elektrik Periyodikleri",
        "yil": {
            "az_tehlikeli": 1,
            "tehlikeli": 1,
            "cok_tehlikeli": 1,
        },
    },
}


def yil_ekle(baslangic_tarihi: date | None, yil: int) -> date | None:
    if not baslangic_tarihi:
        return None
    try:
        return baslangic_tarihi.replace(year=baslangic_tarihi.year + yil)
    except ValueError:
        return baslangic_tarihi.replace(month=2, day=28, year=baslangic_tarihi.year + yil)


def firma_uyarilarini_getir(firma, uyari_gun_esigi: int = 7) -> list[dict]:
    bugun = date.today()
    sinif_kodu = firma.tehlike_sinifi
    sinif_etiketi = dict(TEHLIKE_SINIFI_CHOICES).get(sinif_kodu, sinif_kodu)
    uyarilar = []

    for alan_kodu, kural in SURE_KURALLARI.items():
        baslangic = getattr(firma, f"{alan_kodu}_tarihi", None)
        if not baslangic:
            continue

        gecerlilik_yili = kural["yil"][sinif_kodu]
        bitis_tarihi = yil_ekle(baslangic, gecerlilik_yili)
        kalan_gun = (bitis_tarihi - bugun).days

        if kalan_gun <= uyari_gun_esigi:
            if kalan_gun < 0:
                mesaj = (
                    f"{firma.firma_adi} - {kural['baslik']} ({sinif_etiketi}) "
                    f"süresi {abs(kalan_gun)} gün önce doldu ({bitis_tarihi})."
                )
                seviye = "kritik"
            elif kalan_gun == 0:
                mesaj = (
                    f"{firma.firma_adi} - {kural['baslik']} ({sinif_etiketi}) "
                    f"süresi bugün doluyor ({bitis_tarihi})."
                )
                seviye = "kritik"
            else:
                mesaj = (
                    f"{firma.firma_adi} - {kural['baslik']} ({sinif_etiketi}) "
                    f"süresinin bitmesine {kalan_gun} gün kaldı ({bitis_tarihi})."
                )
                seviye = "uyari"

            uyarilar.append({
                "firma_id": firma.id,
                "firma_adi": firma.firma_adi,
                "madde": kural["baslik"],
                "tehlike_sinifi": sinif_etiketi,
                "bitis_tarihi": bitis_tarihi,
                "kalan_gun": kalan_gun,
                "seviye": seviye,
                "mesaj": mesaj,
            })

    return uyarilar
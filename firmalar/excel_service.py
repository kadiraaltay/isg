import unicodedata
from datetime import date, datetime
from io import BytesIO
from openpyxl import Workbook, load_workbook
from .models import Firma
from .services import TEHLIKE_SINIFI_CHOICES

SUTUN_BASLIKLARI = [
    "1. Firma Adı",
    "2. Firma İli",
    "3. Uzman",
    "4. Doktor",
    "5. Tehlike Sınıfı",
    "6. Risk Analizi Tarihi",
    "7. Acil Durum Planı Tarihi",
    "8. İSG Eğitimleri Tarihi",
    "9. Sağlık Taraması Tarihi",
    "10. Yıllık Eğitim Planı Tarihi",
    "11. Yıllık Çalışma Planı Tarihi",
    "12. Yıllık Değerlendirme Raporu Tarihi",
    "13. Makine Periyodikleri Tarihi",
    "14. Elektrik Periyodikleri Tarihi",
    "15. Defter Açılış Tarihi",
    "15. Defter Bitiş Tarihi",
]

ALAN_ESLESMELERI = {
    "firma_adi": {"1. firma adi", "firma adi", "firma adı", "unvan"},
    "firma_ili": {"2. firma ili", "firma ili", "firma i̇li", "il", "sehir", "şehir"},
    "uzman_adi": {"3. uzman", "uzman atamasi", "uzman ataması", "isg uzmani", "isg uzmanı", "uzman"},
    "doktor_adi": {"4. doktor", "doktor atamasi", "doktor ataması", "isyeri hekimi", "işyeri hekimi", "doktor"},
    "tehlike_sinifi": {"5. tehlike sinifi", "tehlike sinifi", "tehlike sınıfı"},
    "risk_analizi_tarihi": {"6. risk analizi tarihi", "6. risk analizi", "risk analizi", "risk degerlendirmesi"},
    "acil_durum_plani_tarihi": {"7. acil durum plani tarihi", "7. acil durum plani", "acil durum plani", "acil durum planı"},
    "isg_egitimleri_tarihi": {"8. isg egitimleri tarihi", "8. isg egitimleri", "isg egitimleri", "isg eğitimleri", "egitimler"},
    "saglik_taramasi_tarihi": {"9. saglik taramasi tarihi", "9. saglik taramasi", "saglik taramasi", "sağlık taraması"},
    "yillik_egitim_plani_tarihi": {"10. yillik egitim plani tarihi", "10. yillik egitim plani", "yillik egitim plani", "yıllık eğitim planı"},
    "yillik_calisma_plani_tarihi": {"11. yillik calisma plani tarihi", "11. yillik calisma plani", "yillik calisma plani", "yıllık çalışma planı"},
    "yillik_degerlendirme_raporu_tarihi": {
        "12. yillik degerlendirme raporu tarihi",
        "12. yillik degerlendirme raporu",
        "yillik degerlendirme raporu",
        "yıllık değerlendirme raporu",
    },
    "makine_periyodikleri_tarihi": {
        "13. makine periyodikleri tarihi",
        "13. makine periyodikleri",
        "makine periyodikleri",
        "makina periyodikleri",
    },
    "elektrik_periyodikleri_tarihi": {
        "14. elektrik periyodikleri tarihi",
        "14. elektrik periyodikleri",
        "elektrik periyodikleri",
    },
    "defter_acilis_tarihi": {"15. defter acilis tarihi", "defter acilis tarihi", "defter açılış tarihi", "defter acilis"},
    "defter_bitis_tarihi": {"15. defter bitis tarihi", "defter bitis tarihi", "defter bitiş tarihi", "defter bitis"},
}

SINIF_ETIKET_TO_KOD = {
    label.strip().lower(): code for code, label in TEHLIKE_SINIFI_CHOICES
}
SINIF_ETIKET_TO_KOD.update({
    "az tehlikeli": "az_tehlikeli",
    "tehlikeli": "tehlikeli",
    "çok tehlikeli": "cok_tehlikeli",
    "cok tehlikeli": "cok_tehlikeli",
    "az_tehlikeli": "az_tehlikeli",
    "cok_tehlikeli": "cok_tehlikeli",
})

KOD_TO_SINIF_ETIKET = dict(TEHLIKE_SINIFI_CHOICES)


def _norm(metin: str) -> str:
    s = str(metin or "").strip().lower().replace("i̇", "i")
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return " ".join(s.split())


def _tarih_cevir(deger) -> date | None:
    if deger is None or deger == "":
        return None
    if isinstance(deger, datetime):
        return deger.date()
    if isinstance(deger, date):
        return deger
    metin = str(deger).strip()
    if not metin or metin == "-":
        return None
    for fmt in ("%d.%m.%Y", "%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(metin, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"Geçersiz tarih formatı: '{metin}' (Beklenen: GG.AA.YYYY veya YYYY-AA-GG)")


def _tehlike_sinifi_cevir(deger) -> str:
    if not deger or str(deger).strip() == "":
        return "az_tehlikeli"
    anahtar = str(deger).strip().lower()
    if anahtar in SINIF_ETIKET_TO_KOD:
        return SINIF_ETIKET_TO_KOD[anahtar]
    norm_anahtar = _norm(anahtar)
    for k, v in SINIF_ETIKET_TO_KOD.items():
        if _norm(k) == norm_anahtar:
            return v
    raise ValueError(
        f"Geçersiz tehlike sınıfı: '{deger}' (Az Tehlikeli / Tehlikeli / Çok Tehlikeli olmalı)"
    )


def firmalari_excel_olustur(firmalar_qs) -> BytesIO:
    wb = Workbook()
    ws = wb.active
    ws.title = "Firmalarim"
    ws.append(SUTUN_BASLIKLARI)

    for f in firmalar_qs:
        satir = [
            f.firma_adi,
            f.firma_ili,
            f.uzman_adi,
            f.doktor_adi,
            KOD_TO_SINIF_ETIKET.get(f.tehlike_sinifi, f.tehlike_sinifi),
            f.risk_analizi_tarihi,
            f.acil_durum_plani_tarihi,
            f.isg_egitimleri_tarihi,
            f.saglik_taramasi_tarihi,
            f.yillik_egitim_plani_tarihi,
            f.yillik_calisma_plani_tarihi,
            f.yillik_degerlendirme_raporu_tarihi,
            f.makine_periyodikleri_tarihi,
            f.elektrik_periyodikleri_tarihi,
            f.defter_acilis_tarihi,
            f.defter_bitis_tarihi,
        ]
        ws.append(satir)

    tarih_sutun_indexleri = [6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        for col_idx in tarih_sutun_indexleri:
            cell = row[col_idx - 1]
            if isinstance(cell.value, (date, datetime)):
                cell.number_format = "DD.MM.YYYY"

    for col in ws.columns:
        max_len = max(len(str(c.value or "")) for c in col)
        ws.column_dimensions[col[0].column_letter].width = min(max(max_len + 4, 14), 36)

    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer


def _baslik_haritasi_olustur(baslik_satiri: tuple) -> dict[str, int]:
    norm_to_alan = {}
    for alan_adi, adaylar in ALAN_ESLESMELERI.items():
        for aday in adaylar:
            norm_to_alan[_norm(aday)] = alan_adi

    harita = {}
    for idx, baslik in enumerate(baslik_satiri):
        if baslik is None:
            continue
        alan = norm_to_alan.get(_norm(str(baslik)))
        if alan and alan not in harita:
            harita[alan] = idx
    return harita


def excel_den_firma_yukle(excel_dosyasi, kullanici) -> tuple[int, list[str]]:
    wb = load_workbook(filename=excel_dosyasi, data_only=True)
    ws = wb.active

    rows_iter = ws.iter_rows(values_only=True)
    baslik_satiri = next(rows_iter, None)
    if not baslik_satiri:
        return 0, ["Excel dosyası boş görünüyor."]

    harita = _baslik_haritasi_olustur(baslik_satiri)
    if "firma_adi" not in harita:
        return 0, ["Excel başlık satırında 'Firma Adı' sütunu bulunamadı."]

    eklenen_sayisi = 0
    hatalar = []

    for row_idx, row in enumerate(rows_iter, start=2):
        if not row or all(hucre is None or str(hucre).strip() == "" for hucre in row):
            continue

        def deger_al(alan_adi):
            idx = harita.get(alan_adi)
            if idx is None or idx >= len(row):
                return None
            return row[idx]

        raw_ad = deger_al("firma_adi")
        firma_adi = str(raw_ad).strip() if raw_ad is not None else ""
        if not firma_adi:
            hatalar.append(f"Satır {row_idx}: 'Firma Adı' boş bırakılamaz.")
            continue

        raw_il = deger_al("firma_ili")
        firma_ili = str(raw_il).strip() if raw_il is not None and str(raw_il).strip() != "" else "Belirtilmedi"

        raw_uzman = deger_al("uzman_adi")
        uzman_adi = str(raw_uzman).strip() if raw_uzman is not None else ""

        raw_doktor = deger_al("doktor_adi")
        doktor_adi = str(raw_doktor).strip() if raw_doktor is not None else ""

        try:
            tehlike_sinifi = _tehlike_sinifi_cevir(deger_al("tehlike_sinifi"))
            risk_tarih = _tarih_cevir(deger_al("risk_analizi_tarihi"))
            acil_tarih = _tarih_cevir(deger_al("acil_durum_plani_tarihi"))
            egitim_tarih = _tarih_cevir(deger_al("isg_egitimleri_tarihi"))
            saglik_tarih = _tarih_cevir(deger_al("saglik_taramasi_tarihi"))
            yillik_egitim_tarih = _tarih_cevir(deger_al("yillik_egitim_plani_tarihi"))
            yillik_calisma_tarih = _tarih_cevir(deger_al("yillik_calisma_plani_tarihi"))
            yillik_degerlendirme_tarih = _tarih_cevir(deger_al("yillik_degerlendirme_raporu_tarihi"))
            makine_tarih = _tarih_cevir(deger_al("makine_periyodikleri_tarihi"))
            elektrik_tarih = _tarih_cevir(deger_al("elektrik_periyodikleri_tarihi"))
            defter_acilis = _tarih_cevir(deger_al("defter_acilis_tarihi"))
            defter_bitis = _tarih_cevir(deger_al("defter_bitis_tarihi"))
        except ValueError as exc:
            hatalar.append(f"Satır {row_idx}: {exc}")
            continue

        Firma.objects.create(
            olusturan=kullanici,
            firma_adi=firma_adi,
            firma_ili=firma_ili,
            uzman_adi=uzman_adi,
            doktor_adi=doktor_adi,
            tehlike_sinifi=tehlike_sinifi,
            risk_analizi_tarihi=risk_tarih,
            acil_durum_plani_tarihi=acil_tarih,
            isg_egitimleri_tarihi=egitim_tarih,
            saglik_taramasi_tarihi=saglik_tarih,
            yillik_egitim_plani_tarihi=yillik_egitim_tarih,
            yillik_calisma_plani_tarihi=yillik_calisma_tarih,
            yillik_degerlendirme_raporu_tarihi=yillik_degerlendirme_tarih,
            makine_periyodikleri_tarihi=makine_tarih,
            elektrik_periyodikleri_tarihi=elektrik_tarih,
            defter_acilis_tarihi=defter_acilis,
            defter_bitis_tarihi=defter_bitis,
        )
        eklenen_sayisi += 1

    return eklenen_sayisi, hatalar
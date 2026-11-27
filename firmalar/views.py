from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from .forms import FirmaForm
from .models import Firma
from .services import SURE_KURALLARI, TEHLIKE_SINIFI_CHOICES, firma_uyarilarini_getir
from django.http import HttpResponse, request
from .excel_service import excel_den_firma_yukle, firmalari_excel_olustur
from django.http import HttpResponse, JsonResponse
from django.urls import reverse
from django.db.models import Q

MADDE_TANIMLARI = [
    ("risk_analizi", "6. Risk Analizi", True),
    ("acil_durum_plani", "7. Acil Durum Planı", True),
    ("isg_egitimleri", "8. İSG Eğitimleri", True),
    ("saglik_taramasi", "9. Sağlık Taraması", True),
    ("yillik_egitim_plani", "10. Yıllık Eğitim Planı", False),
    ("yillik_calisma_plani", "11. Yıllık Çalışma Planı", False),
    ("yillik_degerlendirme_raporu", "12. Yıllık Değerlendirme Raporu", False),
    ("makine_periyodikleri", "13. Makine Periyodikleri", True),
    ("elektrik_periyodikleri", "14. Elektrik Periyodikleri", True),
]


def giris_view(request):
    if request.user.is_authenticated:
        return redirect("anasayfa")

    if request.method == "POST":
        kullanici_adi = request.POST.get("username", "").strip()
        sifre = request.POST.get("password", "")
        user = authenticate(request, username=kullanici_adi, password=sifre)
        if user is not None:
            login(request, user)
            return redirect(request.POST.get("next") or "anasayfa")
        messages.error(request, "Kullanıcı adı veya şifre hatalı.")

    return render(request, "firmalar/login.html")


@login_required
def cikis_view(request):
    logout(request)
    return redirect("giris")


@login_required
def anasayfa_view(request):
    aktif_bolum = request.GET.get("bolum", "firmalarim")
    arama_metni = request.GET.get("q", "").strip()
    siralama = request.GET.get("sirala", "isim_asc").strip()
    sinif_etiketleri = dict(TEHLIKE_SINIFI_CHOICES)

    firmalar_qs = Firma.objects.filter(olusturan=request.user)
    if not firmalar_qs.exists() and Firma.objects.filter(olusturan__isnull=True).exists():
        firmalar_qs = Firma.objects.filter(olusturan__isnull=True)

    if arama_metni:
        firmalar_qs = firmalar_qs.filter(
            Q(firma_adi__icontains=arama_metni)
            | Q(firma_ili__icontains=arama_metni)
            | Q(uzman_adi__icontains=arama_metni)
            | Q(doktor_adi__icontains=arama_metni)
        )
    siralama_haritasi = {
        "isim_asc": ("firma_adi", "pk"),
        "isim_desc": ("-firma_adi", "-pk"),
        "yeni": ("-olusturulma_tarihi", "-pk"),
        "eski": ("olusturulma_tarihi", "pk"),
    }
    order_fields = siralama_haritasi.get(siralama, ("firma_adi", "pk"))
    firmalar_qs = firmalar_qs.order_by(*order_fields)

    tum_uyarilar = []
    firma_satirlari = []

    for firma in firmalar_qs:
        uyarilar = firma_uyarilarini_getir(firma, uyari_gun_esigi=7)
        tum_uyarilar.extend(uyarilar)

        maddeler = []
        for kod, baslik, sureli_mi in MADDE_TANIMLARI:
            tarih_val = getattr(firma, f"{kod}_tarihi")
            pdf_val = getattr(firma, f"{kod}_pdf")
            bitis_val = firma.bitis_tarihi_getir(kod) if sureli_mi else None
            maddeler.append({
                "kod": kod,
                "baslik": baslik,
                "tarih": tarih_val,
                "bitis": bitis_val,
                "pdf_url": pdf_val.url if pdf_val else None,
                "pdf_adi": pdf_val.name.split("/")[-1] if pdf_val else None,
            })

        firma_satirlari.append({
            "obj": firma,
            "tehlike_sinifi_label": sinif_etiketleri.get(firma.tehlike_sinifi, firma.tehlike_sinifi),
            "maddeler": maddeler,
        })

    form = FirmaForm()

    context = {
        "aktif_bolum": aktif_bolum,
        "arama_metni": arama_metni,
        "siralama": siralama,
        "firma_satirlari": firma_satirlari,
        "tum_uyarilar": tum_uyarilar,
        "form": form,
        "madde_tanimlari": MADDE_TANIMLARI,
        "sure_kurallari_json": SURE_KURALLARI,
    }
    return render(request, "firmalar/anasayfa.html", context)


@login_required
def firma_ekle_view(request):
    if request.method == "POST":
        form = FirmaForm(request.POST, request.FILES)
        if form.is_valid():
            firma = form.save(commit=False)
            firma.olusturan = request.user
            firma.save()
            messages.success(request, f"'{firma.firma_adi}' firması başarıyla eklendi.")
            return redirect("/?bolum=firmalarim")
        messages.error(request, "Lütfen form alanlarını kontrol edin.")
    return redirect("/?bolum=firmalarim")


@login_required
def firma_sil_view(request, pk):
    firma = get_object_or_404(Firma, pk=pk)
    if request.method == "POST":
        ad = firma.firma_adi
        firma.delete()
        messages.success(request, f"'{ad}' firması silindi.")
    return redirect("/?bolum=firmalarim")


@login_required
def excel_indir_view(request):
    firmalar_qs = Firma.objects.filter(olusturan=request.user)
    if not firmalar_qs.exists() and Firma.objects.filter(olusturan__isnull=True).exists():
        firmalar_qs = Firma.objects.filter(olusturan__isnull=True)

    buffer = firmalari_excel_olustur(firmalar_qs)
    response = HttpResponse(
        buffer.getvalue(),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    response["Content-Disposition"] = 'attachment; filename="firmalarim.xlsx"'
    return response


@login_required
def excel_yukle_view(request):
    if request.method == "POST":
        excel_dosyasi = request.FILES.get("excel_dosyasi")
        if not excel_dosyasi:
            messages.error(request, "Lütfen yüklenecek bir .xlsx dosyası seçin.")
            return redirect("/?bolum=firmalarim")

        if not excel_dosyasi.name.lower().endswith(".xlsx"):
            messages.error(request, "Sadece .xlsx uzantılı Excel dosyaları yüklenebilir.")
            return redirect("/?bolum=firmalarim")

        try:
            eklenen, hatalar = excel_den_firma_yukle(excel_dosyasi, request.user)
        except Exception as exc:
            messages.error(request, f"Excel dosyası okunamadı: {exc}")
            return redirect("/?bolum=firmalarim")

        if eklenen > 0:
            messages.success(request, f"Excel'den {eklenen} firma başarıyla yüklendi.")
        for hata in hatalar:
            messages.error(request, hata)

    return redirect("/?bolum=firmalarim")


@login_required
def firma_detay_json_view(request, pk):
    firma = get_object_or_404(Firma, pk=pk)

    def tarih_str(val):
        return val.strftime("%Y-%m-%d") if val else ""

    def pdf_info(field):
        if field and getattr(field, "name", None):
            return {
                "url": field.url,
                "name": field.name.split("/")[-1],
            }
        return None

    data = {
        "id": firma.pk,
        "action_url": reverse("firma_duzenle", kwargs={"pk": firma.pk}),
        "fields": {
            "firma_adi": firma.firma_adi or "",
            "firma_ili": firma.firma_ili or "",
            "uzman_adi": firma.uzman_adi or "",
            "doktor_adi": firma.doktor_adi or "",
            "tehlike_sinifi": firma.tehlike_sinifi or "az_tehlikeli",
            "risk_analizi_tarihi": tarih_str(firma.risk_analizi_tarihi),
            "acil_durum_plani_tarihi": tarih_str(firma.acil_durum_plani_tarihi),
            "isg_egitimleri_tarihi": tarih_str(firma.isg_egitimleri_tarihi),
            "saglik_taramasi_tarihi": tarih_str(firma.saglik_taramasi_tarihi),
            "yillik_egitim_plani_tarihi": tarih_str(firma.yillik_egitim_plani_tarihi),
            "yillik_calisma_plani_tarihi": tarih_str(firma.yillik_calisma_plani_tarihi),
            "yillik_degerlendirme_raporu_tarihi": tarih_str(firma.yillik_degerlendirme_raporu_tarihi),
            "makine_periyodikleri_tarihi": tarih_str(firma.makine_periyodikleri_tarihi),
            "elektrik_periyodikleri_tarihi": tarih_str(firma.elektrik_periyodikleri_tarihi),
            "defter_acilis_tarihi": tarih_str(firma.defter_acilis_tarihi),
            "defter_bitis_tarihi": tarih_str(firma.defter_bitis_tarihi),
        },
        "pdfs": {
            "uzman_atama_pdf": pdf_info(firma.uzman_atama_pdf),
            "doktor_atama_pdf": pdf_info(firma.doktor_atama_pdf),
            "risk_analizi_pdf": pdf_info(firma.risk_analizi_pdf),
            "acil_durum_plani_pdf": pdf_info(firma.acil_durum_plani_pdf),
            "isg_egitimleri_pdf": pdf_info(firma.isg_egitimleri_pdf),
            "saglik_taramasi_pdf": pdf_info(firma.saglik_taramasi_pdf),
            "yillik_egitim_plani_pdf": pdf_info(firma.yillik_egitim_plani_pdf),
            "yillik_calisma_plani_pdf": pdf_info(firma.yillik_calisma_plani_pdf),
            "yillik_degerlendirme_raporu_pdf": pdf_info(firma.yillik_degerlendirme_raporu_pdf),
            "makine_periyodikleri_pdf": pdf_info(firma.makine_periyodikleri_pdf),
            "elektrik_periyodikleri_pdf": pdf_info(firma.elektrik_periyodikleri_pdf),
        },
    }
    return JsonResponse(data)


@login_required
def firma_duzenle_view(request, pk):
    firma = get_object_or_404(Firma, pk=pk)
    if request.method == "POST":
        form = FirmaForm(request.POST, request.FILES, instance=firma)
        if form.is_valid():
            guncel_firma = form.save()
            messages.success(request, f"'{guncel_firma.firma_adi}' bilgileri ve dosyaları güncellendi.")
            return redirect("/?bolum=firmalarim")
        messages.error(request, "Güncelleme sırasında hata oluştu. Lütfen alanları kontrol edin.")
    return redirect("/?bolum=firmalarim")
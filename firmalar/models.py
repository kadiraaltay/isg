import os
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from .services import TEHLIKE_SINIFI_CHOICES, SURE_KURALLARI, yil_ekle


def pdf_dosya_dogrula(dosya):
    uzanti = os.path.splitext(dosya.name)[1].lower()
    if uzanti != ".pdf":
        raise ValidationError("Sadece PDF (.pdf) uzantılı dosya yükleyebilirsiniz.")


def firma_dosya_yolu(instance, filename):
    firma_klasor = f"firma_{instance.pk or 'yeni'}"
    return os.path.join("firmalar", firma_klasor, filename)


class Firma(models.Model):
    olusturan = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="firmalar",
        null=True,
        blank=True,
    )

    firma_adi = models.CharField(max_length=200, verbose_name="Firma Adı")
    firma_ili = models.CharField(max_length=100, verbose_name="Firma İli")
    uzman_adi = models.CharField(max_length=150, verbose_name="Uzman Ataması (Adı)")
    uzman_adi = models.CharField(max_length=150, verbose_name="Uzman Ataması (Adı)")
    uzman_atama_pdf = models.FileField(
        upload_to=firma_dosya_yolu,
        validators=[pdf_dosya_dogrula],
        null=True,
        blank=True,
        verbose_name="Uzman Ataması (PDF)",
    )

    doktor_adi = models.CharField(max_length=150, verbose_name="Doktor Ataması (Adı)")
    doktor_adi = models.CharField(max_length=150, verbose_name="Doktor Ataması (Adı)")
    doktor_atama_pdf = models.FileField(
        upload_to=firma_dosya_yolu,
        validators=[pdf_dosya_dogrula],
        null=True,
        blank=True,
        verbose_name="Doktor Ataması (PDF)",
    )
    
    tehlike_sinifi = models.CharField(
        max_length=20,
        choices=TEHLIKE_SINIFI_CHOICES,
        default="az_tehlikeli",
        verbose_name="Tehlike Sınıfı",
    )

    risk_analizi_tarihi = models.DateField(null=True, blank=True, verbose_name="Risk Analizi Tarihi")
    risk_analizi_pdf = models.FileField(
        upload_to=firma_dosya_yolu,
        validators=[pdf_dosya_dogrula],
        null=True,
        blank=True,
        verbose_name="Risk Analizi (PDF)",
    )

    acil_durum_plani_tarihi = models.DateField(null=True, blank=True, verbose_name="Acil Durum Planı Tarihi")
    acil_durum_plani_pdf = models.FileField(
        upload_to=firma_dosya_yolu,
        validators=[pdf_dosya_dogrula],
        null=True,
        blank=True,
        verbose_name="Acil Durum Planı (PDF)",
    )

    isg_egitimleri_tarihi = models.DateField(null=True, blank=True, verbose_name="İSG Eğitimleri Tarihi")
    isg_egitimleri_pdf = models.FileField(
        upload_to=firma_dosya_yolu,
        validators=[pdf_dosya_dogrula],
        null=True,
        blank=True,
        verbose_name="İSG Eğitimleri (PDF)",
    )

    saglik_taramasi_tarihi = models.DateField(null=True, blank=True, verbose_name="Sağlık Taraması Tarihi")
    saglik_taramasi_pdf = models.FileField(
        upload_to=firma_dosya_yolu,
        validators=[pdf_dosya_dogrula],
        null=True,
        blank=True,
        verbose_name="Sağlık Taraması (PDF)",
    )

    yillik_egitim_plani_tarihi = models.DateField(null=True, blank=True, verbose_name="Yıllık Eğitim Planı Tarihi")
    yillik_egitim_plani_pdf = models.FileField(
        upload_to=firma_dosya_yolu,
        validators=[pdf_dosya_dogrula],
        null=True,
        blank=True,
        verbose_name="Yıllık Eğitim Planı (PDF)",
    )

    yillik_calisma_plani_tarihi = models.DateField(null=True, blank=True, verbose_name="Yıllık Çalışma Planı Tarihi")
    yillik_calisma_plani_pdf = models.FileField(
        upload_to=firma_dosya_yolu,
        validators=[pdf_dosya_dogrula],
        null=True,
        blank=True,
        verbose_name="Yıllık Çalışma Planı (PDF)",
    )

    yillik_degerlendirme_raporu_tarihi = models.DateField(
        null=True, blank=True, verbose_name="Yıllık Değerlendirme Raporu Tarihi"
    )
    yillik_degerlendirme_raporu_pdf = models.FileField(
        upload_to=firma_dosya_yolu,
        validators=[pdf_dosya_dogrula],
        null=True,
        blank=True,
        verbose_name="Yıllık Değerlendirme Raporu (PDF)",
    )

    makine_periyodikleri_tarihi = models.DateField(
        null=True, blank=True, verbose_name="Makine Periyodikleri Tarihi"
    )
    makine_periyodikleri_pdf = models.FileField(
        upload_to=firma_dosya_yolu,
        validators=[pdf_dosya_dogrula],
        null=True,
        blank=True,
        verbose_name="Makine Periyodikleri (PDF)",
    )

    elektrik_periyodikleri_tarihi = models.DateField(
        null=True, blank=True, verbose_name="Elektrik Periyodikleri Tarihi"
    )
    elektrik_periyodikleri_pdf = models.FileField(
        upload_to=firma_dosya_yolu,
        validators=[pdf_dosya_dogrula],
        null=True,
        blank=True,
        verbose_name="Elektrik Periyodikleri (PDF)",
    )

    defter_acilis_tarihi = models.DateField(null=True, blank=True, verbose_name="Defter Açılış Tarihi")
    defter_bitis_tarihi = models.DateField(null=True, blank=True, verbose_name="Defter Bitiş Tarihi")

    olusturulma_tarihi = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-olusturulma_tarihi"]
        verbose_name = "Firma"
        verbose_name_plural = "Firmalar"

    def __str__(self):
        return f"{self.firma_adi} ({self.firma_ili})"

    def bitis_tarihi_getir(self, alan_kodu: str):
        kural = SURE_KURALLARI.get(alan_kodu)
        if not kural:
            return None
        baslangic = getattr(self, f"{alan_kodu}_tarihi", None)
        yil = kural["yil"][self.tehlike_sinifi]
        return yil_ekle(baslangic, yil)
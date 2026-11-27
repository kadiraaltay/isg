from django import forms
from .models import Firma


class FirmaForm(forms.ModelForm):
    class Meta:
        model = Firma
        exclude = ["olusturan", "olusturulma_tarihi"]
        widgets = {
            "firma_adi": forms.TextInput(attrs={"placeholder": "Örn: Anadolu İSG A.Ş."}),
            "firma_ili": forms.TextInput(attrs={"placeholder": "Örn: Denizli"}),
            "uzman_adi": forms.TextInput(attrs={"placeholder": "İSG Uzmanı Adı Soyadı"}),
            "doktor_adi": forms.TextInput(attrs={"placeholder": "İşyeri Hekimi Adı Soyadı"}),
            "tehlike_sinifi": forms.Select(),
            # 6 - 14 Tarihler
            "risk_analizi_tarihi": forms.DateInput(attrs={"type": "date"}),
            "acil_durum_plani_tarihi": forms.DateInput(attrs={"type": "date"}),
            "isg_egitimleri_tarihi": forms.DateInput(attrs={"type": "date"}),
            "saglik_taramasi_tarihi": forms.DateInput(attrs={"type": "date"}),
            "yillik_egitim_plani_tarihi": forms.DateInput(attrs={"type": "date"}),
            "yillik_calisma_plani_tarihi": forms.DateInput(attrs={"type": "date"}),
            "yillik_degerlendirme_raporu_tarihi": forms.DateInput(attrs={"type": "date"}),
            "makine_periyodikleri_tarihi": forms.DateInput(attrs={"type": "date"}),
            "elektrik_periyodikleri_tarihi": forms.DateInput(attrs={"type": "date"}),
            # 15 Defter Tarihleri
            "defter_acilis_tarihi": forms.DateInput(attrs={"type": "date"}),
            "defter_bitis_tarihi": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if field_name.endswith("_pdf"):
                field.widget.attrs["accept"] = ".pdf,application/pdf"
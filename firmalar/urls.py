from django.urls import path
from . import views

urlpatterns = [
    path("giris/", views.giris_view, name="giris"),
    path("cikis/", views.cikis_view, name="cikis"),
    path("", views.anasayfa_view, name="anasayfa"),
    path("firmalar/ekle/", views.firma_ekle_view, name="firma_ekle"),
    path("firmalar/<int:pk>/sil/", views.firma_sil_view, name="firma_sil"),
    path("firmalar/excel/indir/", views.excel_indir_view, name="excel_indir"),
    path("firmalar/excel/yukle/", views.excel_yukle_view, name="excel_yukle"),
    path("firmalar/<int:pk>/json/", views.firma_detay_json_view, name="firma_detay_json"),
    path("firmalar/<int:pk>/duzenle/", views.firma_duzenle_view, name="firma_duzenle"),
]
"""Mini Banka API'si (Lab 1 ve Lab 2).

Çalıştırmak için:  uvicorn banka_api:app --reload
Tarayıcıda deneme ekranı: http://127.0.0.1:8000/docs

Gerçek bir bankanın API'sine çok benzer şekilde çalışır:
- Her istekte bir API anahtarı ister (x-api-key başlığı). Yoksa 401 döner.
- Cevaplar JSON formatındadır.
- Havale yapıldığında bir event (olay) yayınlar; bunu Lab 2'de kullanıyoruz.
"""

from datetime import datetime

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

import olay_kutusu

API_ANAHTARI = "demo-anahtar"

app = FastAPI(
    title="Mini Banka API",
    description="Hari'nin laboratuvarı için örnek banka API'si. Her istekte x-api-key alanına 'demo-anahtar' yaz.",
)

# Bu örnekte veritabanı yerine bellekteki bir sözlük kullanıyoruz.
# Gerçek bankada bu bilgiler Db2 gibi bir veritabanında durur.
HESAPLAR = {
    "TR001": {"sahip": "Ayşe Yılmaz", "bakiye": 15200.0},
    "TR002": {"sahip": "Mehmet Kaya", "bakiye": 3400.0},
    "TR003": {"sahip": "Zeynep Demir", "bakiye": 87500.0},
}


def kimlik_kontrol(anahtar: str | None) -> None:
    """API gateway'in yaptığı işin en basit hali: anahtar yoksa ya da yanlışsa kapıdan sokma."""
    if anahtar != API_ANAHTARI:
        raise HTTPException(status_code=401, detail="Geçersiz ya da eksik API anahtarı")


@app.get("/hesaplar/{hesap_no}/bakiye")
def bakiye_getir(hesap_no: str, x_api_key: str | None = Header(default=None)):
    """Bir hesabın güncel bakiyesini döner."""
    kimlik_kontrol(x_api_key)
    if hesap_no not in HESAPLAR:
        raise HTTPException(status_code=404, detail="Hesap bulunamadı")
    hesap = HESAPLAR[hesap_no]
    return {"hesap_no": hesap_no, "sahip": hesap["sahip"], "bakiye": hesap["bakiye"], "para_birimi": "TRY"}


class HavaleIstegi(BaseModel):
    kaynak: str
    hedef: str
    tutar: float
    aciklama: str = ""


@app.post("/havale")
def havale_yap(istek: HavaleIstegi, x_api_key: str | None = Header(default=None)):
    """Bir hesaptan diğerine para gönderir ve 'havale_yapildi' olayını yayınlar."""
    kimlik_kontrol(x_api_key)
    if istek.kaynak not in HESAPLAR or istek.hedef not in HESAPLAR:
        raise HTTPException(status_code=404, detail="Hesap bulunamadı")
    if istek.tutar <= 0:
        raise HTTPException(status_code=400, detail="Tutar sıfırdan büyük olmalı")
    if HESAPLAR[istek.kaynak]["bakiye"] < istek.tutar:
        raise HTTPException(status_code=400, detail="Bakiye yetersiz")

    # İş kuralları geçti: bakiyeleri güncelle (gerçekte bu bir veritabanı işlemidir).
    HESAPLAR[istek.kaynak]["bakiye"] -= istek.tutar
    HESAPLAR[istek.hedef]["bakiye"] += istek.tutar

    # Lab 2: "şu oldu" haberini yayınla. API cevabını beklemeyen herkes bunu okuyabilir.
    olay = {
        "olay": "havale_yapildi",
        "zaman": datetime.now().isoformat(timespec="seconds"),
        "kaynak": istek.kaynak,
        "hedef": istek.hedef,
        "tutar": istek.tutar,
        "aciklama": istek.aciklama,
    }
    offset = olay_kutusu.yayinla("havaleler", olay)

    return {
        "durum": "basarili",
        "kaynak_yeni_bakiye": HESAPLAR[istek.kaynak]["bakiye"],
        "olay_topic": "havaleler",
        "olay_offset": offset,
    }

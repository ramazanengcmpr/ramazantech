"""Görsel panel: bütün lab'ı tek ekrandan, butonlarla gösterir. Kod yazmak gerekmez.

Çalıştırmak için:  uvicorn panel:app
Sonra tarayıcıda ana sayfayı aç (Codespaces'te 'Open in Browser').

Panel arka planda gerçek parçaları kullanır: banka_api (API), olay_kutusu (event),
tuketici (fraud/sms/rapor), rag_hazirla/rag_sor (RAG), mcp_sunucu (gerçek MCP).
"""

import json
import shutil
import sys
from pathlib import Path

from fastapi.responses import HTMLResponse
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from pydantic import BaseModel

import olay_kutusu
import rag_hazirla
import tuketici
from banka_api import HESAPLAR, app
from rag_sor import ara

KLASOR = Path(__file__).parent
TOPIC = "havaleler"
GRUPLAR = ["fraud", "sms", "rapor"]

# Her ders temiz başlasın: eski event'leri sil, RAG indeksini kur.
shutil.rmtree(KLASOR / "veri", ignore_errors=True)
rag_hazirla.main()

aktif = {g: True for g in GRUPLAR}
gecmis = {g: [] for g in GRUPLAR}
ciktilar = {g: [] for g in GRUPLAR}
katalog = json.loads((KLASOR / "mcp_katalog.json").read_text(encoding="utf-8"))


def tuketicileri_calistir() -> None:
    for g in GRUPLAR:
        if not aktif[g]:
            continue
        for offset, olay in olay_kutusu.oku(TOPIC, olay_kutusu.offset_al(g, TOPIC)):
            gecmis[g].append(olay)
            sonuc = tuketici.SISTEMLER[g](olay, gecmis[g])
            ciktilar[g].append({"offset": offset, "metin": sonuc, "alarm": sonuc.startswith("ALARM")})
            olay_kutusu.offset_kaydet(g, TOPIC, offset + 1)


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def ana_sayfa():
    return (KLASOR / "panel.html").read_text(encoding="utf-8")


@app.get("/panel/durum", include_in_schema=False)
def durum():
    tuketicileri_calistir()
    return {
        "hesaplar": HESAPLAR,
        "olaylar": [{"offset": o, **e} for o, e in olay_kutusu.oku(TOPIC, 0)],
        "tuketiciler": {
            g: {"aktif": aktif[g], "offset": olay_kutusu.offset_al(g, TOPIC), "ciktilar": ciktilar[g][-8:]}
            for g in GRUPLAR
        },
    }


@app.post("/panel/tuketici/{grup}/{islem}", include_in_schema=False)
def tuketici_islem(grup: str, islem: str):
    if islem == "durdur":
        aktif[grup] = False
    elif islem == "baslat":
        aktif[grup] = True
    elif islem == "bastan":
        olay_kutusu.offset_kaydet(grup, TOPIC, 0)
        gecmis[grup].clear()
        ciktilar[grup].clear()
        aktif[grup] = True
    return {"tamam": True}


@app.get("/panel/rag", include_in_schema=False)
def rag(soru: str):
    sonuclar = ara(soru)
    baglam = "\n".join(f"[{p['kaynak']}] {p['metin']}" for s, p in sonuclar if s > 0)
    prompt = (
        "Sadece aşağıdaki bağlamı kullanarak cevap ver. Bağlamda yoksa 'bilmiyorum' de.\n\n"
        f"BAĞLAM:\n{baglam or '(ilgili parça bulunamadı)'}\n\nSORU: {soru}"
    )
    en_iyi_skor, en_iyi = sonuclar[0]
    return {
        "parcalar": [{"skor": round(s, 2), "kaynak": p["kaynak"], "metin": p["metin"]} for s, p in sonuclar],
        "prompt": prompt,
        "cevap": en_iyi["metin"] if en_iyi_skor >= 0.1 else None,
        "kaynak": en_iyi["kaynak"] if en_iyi_skor >= 0.1 else None,
    }


@app.post("/panel/rag/indeksle", include_in_schema=False)
def rag_indeksle():
    rag_hazirla.main()
    return {"tamam": True}


@app.get("/panel/belge/{ad}", include_in_schema=False)
def belge_oku(ad: str):
    return {"metin": (KLASOR / "belgeler" / Path(ad).name).read_text(encoding="utf-8")}


class Belge(BaseModel):
    metin: str


@app.post("/panel/belge/{ad}", include_in_schema=False)
def belge_yaz(ad: str, belge: Belge):
    (KLASOR / "belgeler" / Path(ad).name).write_text(belge.metin, encoding="utf-8")
    rag_hazirla.main()
    return {"tamam": True}


async def mcp_ile(islem):
    """Gerçek MCP sunucusunu başlatır, bağlanır ve verilen işlemi yapar."""
    sunucu = StdioServerParameters(command=sys.executable, args=["mcp_sunucu.py"], cwd=str(KLASOR))
    async with stdio_client(sunucu) as (okuma, yazma):
        async with ClientSession(okuma, yazma) as oturum:
            await oturum.initialize()
            return await islem(oturum)


def katalog_kaydi(ad: str) -> dict:
    return next(s for s in katalog["sunucular"] if s["ad"] == ad)


@app.get("/panel/mcp/katalog", include_in_schema=False)
def mcp_katalog():
    return katalog


@app.post("/panel/mcp/katalog/{ad}/{durum}", include_in_schema=False)
def mcp_katalog_degistir(ad: str, durum: str):
    katalog_kaydi(ad)["durum"] = durum
    return {"tamam": True}


@app.get("/panel/mcp/araclar", include_in_schema=False)
async def mcp_araclar():
    kayit = katalog_kaydi("mini-banka")
    if kayit["durum"] != "onayli":
        return {"engel": "mini-banka sunucusu katalogda onaylı değil. Ajan bağlanamaz."}

    async def listele(oturum):
        araclar = await oturum.list_tools()
        return [
            {"ad": a.name, "aciklama": a.description, "parametreler": list(a.input_schema.get("properties", {}).keys())}
            for a in araclar.tools
        ]

    return {"araclar": await mcp_ile(listele)}


class AracCagrisi(BaseModel):
    arac: str
    argumanlar: dict
    onay: bool | None = None


@app.post("/panel/mcp/cagir", include_in_schema=False)
async def mcp_cagir(cagri: AracCagrisi):
    kayit = katalog_kaydi("mini-banka")
    if kayit["durum"] != "onayli":
        return {"durum": "engellendi", "mesaj": "Katalog bu sunucuya izin vermiyor."}
    if cagri.arac in kayit["onay_gerektiren_araclar"] and cagri.onay is None:
        return {"durum": "onay_gerekli"}
    if cagri.onay is False:
        return {"durum": "iptal", "mesaj": "İnsan onay vermedi, ajan işlemi yapamadı."}

    async def cagir(oturum):
        sonuc = await oturum.call_tool(cagri.arac, arguments=cagri.argumanlar)
        return "\n".join(getattr(p, "text", str(p)) for p in sonuc.content)

    return {"durum": "tamam", "sonuc": await mcp_ile(cagir)}

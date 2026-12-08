"""RAG adım 1: belgeleri parçala ve indeksle (Lab 3).

Kullanım: python rag_hazirla.py

Gerçek sistemde bu adımda her parça bir embedding modeline verilir ve çıkan vektör
bir vektör veritabanına (Milvus, watsonx.data içindeki gibi) yazılır.
Burada aynı fikri basit bir yöntemle (TF-IDF) yapıyoruz ki her şey gözle görülsün.
"""

import json
import math
import re
from collections import Counter
from pathlib import Path

BELGELER = Path(__file__).parent / "belgeler"
INDEKS = Path(__file__).parent / "veri" / "rag_indeks.json"

DURAK_KELIMELER = {
    "ve", "ile", "bu", "bir", "da", "de", "için", "en", "ne", "kadar", "olarak", "ise",
    "her", "veya", "ayrıca", "tarafından", "içinde", "dahil", "değildir", "yapılır",
}


def kelimelere_ayir(metin: str) -> list[str]:
    """Küçük harf, noktalama yok, durak kelimeler yok, kelime kökü için ilk 5 harf."""
    metin = metin.replace("I", "ı").replace("İ", "i").lower()
    kelimeler = re.findall(r"[a-zçğıöşü0-9]+", metin)
    return [k[:5] for k in kelimeler if k not in DURAK_KELIMELER and len(k) > 1]


def parcala() -> list[dict]:
    """Chunking: her belgeyi paragraflara böl. Her paragraf bir 'parça' olur."""
    parcalar = []
    for dosya in sorted(BELGELER.glob("*.md")):
        for paragraf in dosya.read_text(encoding="utf-8").split("\n\n"):
            paragraf = paragraf.strip()
            if paragraf and not paragraf.startswith("#"):
                parcalar.append({"kaynak": dosya.name, "metin": paragraf})
    return parcalar


def main() -> None:
    parcalar = parcala()
    belge_sayisi = len(parcalar)
    kac_parcada = Counter()
    for p in parcalar:
        p["kelimeler"] = kelimelere_ayir(p["metin"])
        kac_parcada.update(set(p["kelimeler"]))

    idf = {k: math.log((1 + belge_sayisi) / (1 + n)) + 1 for k, n in kac_parcada.items()}
    for p in parcalar:
        sayim = Counter(p["kelimeler"])
        p["vektor"] = {k: sayim[k] * idf[k] for k in sayim}
        del p["kelimeler"]

    INDEKS.parent.mkdir(parents=True, exist_ok=True)
    INDEKS.write_text(json.dumps({"idf": idf, "parcalar": parcalar}, ensure_ascii=False), encoding="utf-8")

    print(f"{len(list(BELGELER.glob('*.md')))} belge okundu, {belge_sayisi} parçaya bölündü.")
    print(f"İndeks kaydedildi: {INDEKS.relative_to(Path(__file__).parent)}")
    print("Örnek parça:", parcalar[0]["kaynak"], "→", parcalar[0]["metin"][:80], "...")


if __name__ == "__main__":
    main()

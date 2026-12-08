"""RAG adım 2: soru sor, ilgili parçaları bul, modele gidecek prompt'u kur (Lab 3).

Kullanım: python rag_sor.py "Yurt dışı harcırah limiti ne kadar?"

Burada gerçek bir LLM çağırmıyoruz. Modele gidecek prompt'u ekrana basıyoruz;
cevap olarak da en iyi eşleşen parçayı kaynağıyla gösteriyoruz. Gerçek sistemde
bu prompt watsonx.ai'deki bir modele (Granite gibi) gider.
"""

import json
import math
import sys
from collections import Counter
from pathlib import Path

from rag_hazirla import INDEKS, kelimelere_ayir


def benzerlik(a: dict, b: dict) -> float:
    """Kosinüs benzerliği: iki vektör ne kadar aynı yöne bakıyor (0 ile 1 arası)."""
    ortak = sum(a[k] * b[k] for k in a if k in b)
    boy = math.sqrt(sum(v * v for v in a.values())) * math.sqrt(sum(v * v for v in b.values()))
    return ortak / boy if boy else 0.0


def ara(soru: str, k: int = 3) -> list[tuple[float, dict]]:
    if not INDEKS.exists():
        sys.exit("Önce indeks oluştur: python rag_hazirla.py")
    indeks = json.loads(INDEKS.read_text(encoding="utf-8"))
    idf = indeks["idf"]
    sayim = Counter(kelimelere_ayir(soru))
    soru_vektor = {w: n * idf[w] for w, n in sayim.items() if w in idf}
    skorlar = [(benzerlik(soru_vektor, p["vektor"]), p) for p in indeks["parcalar"]]
    return sorted(skorlar, key=lambda x: x[0], reverse=True)[:k]


def main() -> None:
    soru = " ".join(sys.argv[1:]) or input("Sorun: ")
    sonuclar = ara(soru)

    print("\n1) RETRIEVAL: belgelerde en ilgili parçalar")
    for skor, p in sonuclar:
        print(f"   skor {skor:.2f} | {p['kaynak']} | {p['metin'][:90]}...")

    baglam = "\n".join(f"[{p['kaynak']}] {p['metin']}" for skor, p in sonuclar if skor > 0)
    prompt = (
        "Sadece aşağıdaki bağlamı kullanarak cevap ver. Bağlamda yoksa 'bilmiyorum' de.\n\n"
        f"BAĞLAM:\n{baglam or '(ilgili parça bulunamadı)'}\n\nSORU: {soru}"
    )
    print("\n2) AUGMENTATION: modele gidecek prompt")
    print("   " + prompt.replace("\n", "\n   "))

    print("\n3) GENERATION (simülasyon): cevap")
    en_iyi_skor, en_iyi = sonuclar[0]
    if en_iyi_skor < 0.1:
        print("   Bu konuda belgelerde bilgi bulamadım. (Model uydurmasın diye 'bilmiyorum' diyor.)")
    else:
        print(f"   {en_iyi['metin']}")
        print(f"   Kaynak: {en_iyi['kaynak']}")


if __name__ == "__main__":
    main()

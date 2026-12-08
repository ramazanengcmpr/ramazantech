"""Mini Kafka (Lab 2).

Gerçek Kafka/Confluent'in temel fikirlerini birkaç satırla taklit eder:
- topic: event'lerin sırayla yazıldığı bir kayıt defteri (burada bir dosya, her satır bir event)
- offset: bir event'in defterdeki sıra numarası (0, 1, 2, ...)
- consumer group: aynı topic'i okuyan her sistemin kendi "nerede kaldım" bilgisi
- retention: event'ler okununca silinmez; yeni gelen biri baştan okuyabilir (replay)
"""

import json
from pathlib import Path

KLASOR = Path(__file__).parent / "veri"


def _topic_dosyasi(topic: str) -> Path:
    yol = KLASOR / "topics" / f"{topic}.jsonl"
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.touch(exist_ok=True)
    return yol


def _offset_dosyasi(grup: str, topic: str) -> Path:
    yol = KLASOR / "offsets" / f"{grup}__{topic}.txt"
    yol.parent.mkdir(parents=True, exist_ok=True)
    return yol


def yayinla(topic: str, olay: dict) -> int:
    """Producer: event'i topic'in sonuna ekler ve offset'ini döner."""
    yol = _topic_dosyasi(topic)
    with yol.open("r", encoding="utf-8") as f:
        offset = sum(1 for _ in f)
    with yol.open("a", encoding="utf-8") as f:
        f.write(json.dumps(olay, ensure_ascii=False) + "\n")
    return offset


def oku(topic: str, baslangic: int) -> list[tuple[int, dict]]:
    """Consumer: verilen offset'ten itibaren bütün event'leri döner."""
    yol = _topic_dosyasi(topic)
    sonuc = []
    with yol.open("r", encoding="utf-8") as f:
        for offset, satir in enumerate(f):
            if offset >= baslangic and satir.strip():
                sonuc.append((offset, json.loads(satir)))
    return sonuc


def offset_al(grup: str, topic: str) -> int:
    yol = _offset_dosyasi(grup, topic)
    return int(yol.read_text()) if yol.exists() else 0


def offset_kaydet(grup: str, topic: str, offset: int) -> None:
    _offset_dosyasi(grup, topic).write_text(str(offset))

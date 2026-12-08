"""Consumer (Lab 2): 'havaleler' topic'ini okuyan sistemler.

Kullanım:
  python tuketici.py fraud           # fraud sistemi
  python tuketici.py sms             # SMS sistemi
  python tuketici.py rapor --bastan  # rapor sistemi, topic'i en baştan okur (replay)

Durdurmak için Ctrl+C. Her sistem nerede kaldığını ayrı tutar (offset);
kapatıp açtığında kaldığı yerden devam eder.
"""

import sys
import time
from datetime import datetime

import olay_kutusu

TOPIC = "havaleler"


def fraud(olay: dict, gecmis: list[dict]) -> str:
    """Basit fraud kuralları. Gerçekte bu kurallar Confluent'te Flink ile yazılır."""
    if olay["tutar"] >= 10000:
        return f"ALARM: yüksek tutar ({olay['tutar']:.0f} TL), {olay['kaynak']} hesabını kontrol et"
    zaman = datetime.fromisoformat(olay["zaman"])
    son_bir_dakika = [
        o for o in gecmis
        if o["kaynak"] == olay["kaynak"] and (zaman - datetime.fromisoformat(o["zaman"])).total_seconds() <= 60
    ]
    if len(son_bir_dakika) >= 3:
        return f"ALARM: {olay['kaynak']} bir dakikada {len(son_bir_dakika)} havale yaptı"
    return "normal"


def sms(olay: dict, gecmis: list[dict]) -> str:
    return f"SMS gönderildi → {olay['kaynak']}: {olay['tutar']:.0f} TL havaleniz {olay['hedef']} hesabına ulaştı."


def rapor(olay: dict, gecmis: list[dict]) -> str:
    toplam = sum(o["tutar"] for o in gecmis)
    return f"Rapor güncellendi: bugüne kadar {len(gecmis)} havale, toplam {toplam:.0f} TL"


SISTEMLER = {"fraud": fraud, "sms": sms, "rapor": rapor}


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] not in SISTEMLER:
        print("Kullanım: python tuketici.py [fraud|sms|rapor] [--bastan]")
        sys.exit(1)
    grup = sys.argv[1]
    isle = SISTEMLER[grup]

    if "--bastan" in sys.argv:
        olay_kutusu.offset_kaydet(grup, TOPIC, 0)
        print(f"[{grup}] Offset sıfırlandı: topic en baştan okunacak (replay).")

    print(f"[{grup}] '{TOPIC}' topic'ini dinliyorum. Kaldığım yer: offset {olay_kutusu.offset_al(grup, TOPIC)}. Durdurmak için Ctrl+C.")
    gecmis: list[dict] = [olay for _, olay in olay_kutusu.oku(TOPIC, 0)][: olay_kutusu.offset_al(grup, TOPIC)]
    try:
        while True:
            for offset, olay in olay_kutusu.oku(TOPIC, olay_kutusu.offset_al(grup, TOPIC)):
                gecmis.append(olay)
                print(f"[{grup}] offset {offset}: {olay['kaynak']} → {olay['hedef']}, {olay['tutar']:.0f} TL | {isle(olay, gecmis)}")
                olay_kutusu.offset_kaydet(grup, TOPIC, offset + 1)
            time.sleep(1)
    except KeyboardInterrupt:
        print(f"\n[{grup}] Durduruldu. Kaldığım yer: offset {olay_kutusu.offset_al(grup, TOPIC)}.")


if __name__ == "__main__":
    main()

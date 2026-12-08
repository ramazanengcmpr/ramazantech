"""MCP istemcisi (Lab 4): bir yapay zekâ ajanının MCP sunucusunu nasıl gördüğünü simüle eder.

Kullanım (banka API'si açıkken):  python mcp_istemci.py

Adımlar:
1) Katalog kontrolü: bu ajan bu sunucuya bağlanabilir mi?
2) Sunucuya bağlan ve araçları listele (ajanın gördüğü 'menü').
3) Araçları çağır. Riskli araçta insan onayı iste (human in the loop).
"""

import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

KATALOG = json.loads((Path(__file__).parent / "mcp_katalog.json").read_text(encoding="utf-8"))
AJAN = "musteri-asistani"
SUNUCU = "mini-banka"


def katalog_kontrol(sunucu_adi: str, ajan: str) -> dict:
    for s in KATALOG["sunucular"]:
        if s["ad"] == sunucu_adi:
            if s["durum"] != "onayli":
                sys.exit(f"ENGELLENDİ: {sunucu_adi} katalogda onaylı değil. Neden: {s.get('red_nedeni', '-')}")
            if ajan not in s["izin_verilen_ajanlar"]:
                sys.exit(f"ENGELLENDİ: {ajan} ajanının {sunucu_adi} sunucusunu kullanma izni yok.")
            return s
    sys.exit(f"ENGELLENDİ: {sunucu_adi} katalogda hiç yok.")


def metin(sonuc) -> str:
    return "\n".join(getattr(p, "text", str(p)) for p in sonuc.content)


async def main() -> None:
    print(f"1) KATALOG: '{AJAN}' ajanı '{SUNUCU}' sunucusuna bağlanmak istiyor...")
    kayit = katalog_kontrol(SUNUCU, AJAN)
    print(f"   İzin verildi. Sahibi: {kayit['sahibi']}, risk: {kayit['risk']}, onay isteyen araçlar: {kayit['onay_gerektiren_araclar']}")

    sunucu = StdioServerParameters(command=sys.executable, args=["mcp_sunucu.py"], cwd=str(Path(__file__).parent))
    async with stdio_client(sunucu) as (okuma, yazma):
        async with ClientSession(okuma, yazma) as oturum:
            await oturum.initialize()

            print("\n2) ARAÇ LİSTESİ: ajanın gördüğü menü")
            araclar = await oturum.list_tools()
            for arac in araclar.tools:
                parametreler = ", ".join(arac.input_schema.get("properties", {}).keys())
                print(f"   - {arac.name}({parametreler}): {arac.description}")

            print("\n3) ÇAĞRILAR: kullanıcı 'TR001 hesabımda ne kadar var?' diye sordu")
            sonuc = await oturum.call_tool("bakiye_sorgula", arguments={"hesap_no": "TR001"})
            print("   bakiye_sorgula →", metin(sonuc))

            print("\n   Kullanıcı 'Yurt dışı harcırah limiti ne kadar?' diye sordu")
            sonuc = await oturum.call_tool("yonetmelik_ara", arguments={"soru": "Yurt dışı harcırah limiti ne kadar?"})
            print("   yonetmelik_ara →", metin(sonuc)[:160], "...")

            print("\n   Kullanıcı 'TR002 hesabına 500 TL gönder' dedi")
            arac_adi = "havale_yap"
            argumanlar = {"kaynak": "TR001", "hedef": "TR002", "tutar": 500, "aciklama": "ajan ile havale"}
            if arac_adi in kayit["onay_gerektiren_araclar"]:
                cevap = input(f"   ONAY GEREKLİ: {arac_adi} {argumanlar} çalıştırılsın mı? (e/h): ").strip().lower()
                if cevap != "e":
                    print("   İptal edildi. Ajan para gönderemedi, çünkü insan onay vermedi.")
                    return
            sonuc = await oturum.call_tool(arac_adi, arguments=argumanlar)
            print("   havale_yap →", metin(sonuc))


if __name__ == "__main__":
    asyncio.run(main())

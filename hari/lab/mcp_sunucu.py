"""MCP sunucusu (Lab 4): Mini Banka'yı yapay zekâ ajanlarına açan 'adaptör'.

Bu dosyayı elle çalıştırmana gerek yok; mcp_istemci.py onu kendisi başlatır.
Önce banka API'si açık olmalı (uvicorn banka_api:app).

Dikkat et: MCP sunucusu yeni bir iş mantığı yazmıyor. Var olan API'yi çağırıyor.
Yaptığı tek ek iş, her aracı (tool) bir yapay zekânın anlayacağı şekilde tarif etmek.
"""

import logging

import httpx
from mcp.server.mcpserver import MCPServer

from rag_sor import ara

API = "http://127.0.0.1:8000"
BASLIK = {"x-api-key": "demo-anahtar"}

logging.getLogger("httpx").setLevel(logging.WARNING)

mcp = MCPServer("Mini Banka")


@mcp.tool()
def bakiye_sorgula(hesap_no: str) -> dict:
    """Bir banka hesabının güncel bakiyesini getirir. hesap_no örneği: TR001"""
    cevap = httpx.get(f"{API}/hesaplar/{hesap_no}/bakiye", headers=BASLIK)
    return cevap.json()


@mcp.tool()
def havale_yap(kaynak: str, hedef: str, tutar: float, aciklama: str = "") -> dict:
    """Bir hesaptan başka bir hesaba para gönderir. Geri alınamaz, dikkatli kullan."""
    cevap = httpx.post(
        f"{API}/havale",
        headers=BASLIK,
        json={"kaynak": kaynak, "hedef": hedef, "tutar": tutar, "aciklama": aciklama},
    )
    return cevap.json()


@mcp.tool()
def yonetmelik_ara(soru: str) -> str:
    """Bankanın iç yönetmeliklerinde (harcırah, kredi kartı, uzaktan çalışma) arama yapar."""
    sonuclar = ara(soru, k=2)
    return "\n".join(f"[{p['kaynak']}] {p['metin']}" for skor, p in sonuclar if skor > 0)


if __name__ == "__main__":
    mcp.run()

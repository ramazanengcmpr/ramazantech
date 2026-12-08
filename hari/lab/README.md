# Hari Lab: API, event, RAG, MCP

Hari, bu klasör bizim uygulamalı dersimiz için. Hiçbir şey kurman gerekmiyor; her şey tarayıcıda, GitHub Codespaces içinde çalışıyor.

## Açılış

1. GitHub hesabınla giriş yap.
2. Şu linki aç: https://codespaces.new/ramazanengcmpr/ramazantech?devcontainer_path=.devcontainer/hari-lab/devcontainer.json
3. "Create codespace" de. İlk açılış 2-3 dakika sürer, kurulum kendiliğinden yapılır.
4. Altta Terminal açılınca şunu yaz: `cd hari/lab`

Her lab için yeni terminal gerekirse sağ üstteki `+` işaretine bas ve yine `cd hari/lab` yaz.

## Lab 1: API

```
uvicorn banka_api:app --reload
```
Sağ altta çıkan "Open in Browser" butonuna bas, adresin sonuna `/docs` ekle. Her istekte `x-api-key` alanına `demo-anahtar` yaz.

Dene: TR001 bakiyesi, anahtarsız istek (401), olmayan hesap TR999 (404), TR003'ten TR002'ye havale.

## Lab 2: Event (mini Confluent)

API açık kalsın. İki yeni terminal aç:
```
python tuketici.py fraud
python tuketici.py sms
```
/docs ekranından havaleler yap ve terminallere bak. Sonra birini Ctrl+C ile kapat, havale yap, tekrar aç: kaldığı yerden devam eder. En sonda:
```
python tuketici.py rapor --bastan
```

## Lab 3: RAG

```
python rag_hazirla.py
python rag_sor.py "Yurt dışı harcırah limiti ne kadar?"
python rag_sor.py "Kantinde yemek kaç lira?"
```
`belgeler/` içindeki bir sayıyı değiştir, `rag_hazirla.py`'yi tekrar çalıştır, aynı soruyu sor.

## Lab 4: MCP

API açıkken:
```
python mcp_istemci.py
```
Havale onayı sorulunca bir kez `e`, bir kez `h` de. Sonra `mcp_katalog.json` içinde mini-banka'nın durumunu `reddedildi` yap ve tekrar çalıştır.

@ramazantech

# Ödev: Mini sunum (lab dersi sonrası)

Hari, bugün baştan sona küçük bir banka kurdun. Bu ödevde onu kendi cümlelerinle anlatmanı istiyorum.

**Format:** 3 slayt, 5 dakika. Bir sonraki dersin başında sunacaksın.

## Slayt 1: Bugün kurduğumuz banka

Tek bir şema çiz ve bir havalenin yolculuğunu anlat:

Mobil uygulama → API → havale → event → fraud / SMS / rapor
Asistan → RAG ile yönetmelik → MCP ile bakiye ve havale

Her kutunun altına bir cümle yaz: Bu parça ne iş yapıyor?

## Slayt 2: Müşteri senaryosu

Bir banka sana şunu söylüyor: "Dolandırıcılığı anında yakalamak istiyoruz. Bir de çalışanlarımız için yönetmeliklerden cevap veren, gerekirse işlem de yapabilen bir asistan istiyoruz."

Bu iki ihtiyaç için hangi parça nereye oturur? Şunları kullan:
- API Connect
- Confluent (Kafka ve Flink)
- watsonx.ai
- watsonx.data
- MCP kataloğu ve insan onayı

## Slayt 3: Müşteriden gelebilecek 3 soru

Her birine iki üç cümlelik bir cevap yaz:

1. "API'lerimizi dışarı açarsak güvenli mi?"
2. "Yapay zekâ yanlış cevap verirse ne olur?"
3. "Ajan kendi kafasına göre para gönderebilir mi?"

## İpuçları

- Codespace'i tekrar açabilirsin. Terminalde `cd hari/lab` ve ardından `uvicorn panel:app` yazman yeterli.
- MCP şemaları: `hari/mcp_sema.html`
- Teknik kelimeleri kullan ama her birini bir cümleyle açıkla. Karşında teknik bilgisi olmayan bir müşteri varmış gibi anlat.
- Sunumdan sonra sana iki soru soracağım: "Kafka ile Flink arasındaki fark ne?" ve "API, application layer ve database nasıl ilişkili?"

@ramazantech

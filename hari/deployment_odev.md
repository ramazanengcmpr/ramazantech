# Haftalık sunum: Bir banka için production mimarisi

Hari, lab'da kurduğumuz mini bankayı gerçek bir bankaya dönüştürmeni istiyorum.

**Format:** 5–7 slayt, 10 dakika. Bir sonraki haftanın ilk dersinde sunacaksın.

## Slaytlar

1. **Bugünkü hali:** Lab'daki banka neden production'a çıkamaz? (Standalone, veri bellekte, tek hata noktası)
2. **Uygulama katmanı:** API ve iş kuralları kaç sunucuda, nasıl çalışacak? (Application server, load balancer, scale out, OpenShift)
3. **Veri katmanı:** Db2 nasıl korunacak? HADR mı, pureScale mı? Neden?
4. **Event katmanı:** Confluent kaç broker ile kurulmalı, replication factor kaç olmalı? Analiz için veri cloud'a gidecekse bu nasıl olur? (Cluster Linking)
5. **Felaket senaryosu:** İstanbul'daki veri merkezi giderse ne olur? RPO ve RTO hedefin ne?
6. **Maliyet:** Müşteri "neden 3 sunucu, neden bu kadar pahalı?" derse cevabın ne?
7. (İsteğe bağlı) Tek sayfalık bir mimari şema

## İpuçları

- Görseller: `hari/deployment_gorseller.html`
- Müşteriye sunar gibi anlat. Her teknik kelimeyi bir cümleyle açıkla.
- Ana soruyu unutma: "Bu sistem bir saat kapalı kalırsa ne kaybettirir?"

@ramazantech

# Qerar jurnali

## 1. Denevarlik: bir hadise = bir setir
- Secim: fakt cedvelinin denevarliyi bir hadise (`event_id`), 25000 setir.
- Redd edilen: ay x filial x element uzre onceden cemlenmis fakt cedveli.
- Sebeb: cemlenmis cedvelden sonra gunluk ve sexs uzre suallara cavab vermek olmur, hadise denevarliyindan ise a-e sorgularinin hamisi (filial x ay, top elementler, SCD 2) hesablana bilir. 25000 setir DuckDB ucun kicikdir, yigim lazim deyil.

## 2. Surroqat acar: dim_person ucun person_key
- Secim: her olcude ardicil `*_key` surroqat acari (sequence), tebii acar (`person_id`) ayrica sutunda.
- Redd edilen: `person_id`-ni birbasa fakt cedvelinin acari etmek.
- Sebeb: SCD 2-de eyni sexsin bir nece setiri var (meselen person_id 6 2 versiyadir: person_key 6, 812). `person_id` tekrarlanir, ona gore tek basina acar ola bilmez. Fakt hadise anindaki versiyaya baglanir.

## 3. SCD tipi: dim_person ucun tip 2
- Secim: `valid_from`, `valid_to`, `is_current` ile tip 2; hadise `valid_from <= tarix < valid_to` versiyasina baglanir.
- Redd edilen: tip 1 (uzerine yazmaq) ve tip 3 (yalniz evvelki deyeri saxlamaq).
- Sebeb: tip 1-de 38 deyisiklik kecmis gelirin filiallar arasinda yerini deyisir (e sorgusunda filiallar uzre mutleq ferqlerin cemi 9123.68). Tip 3 yalniz bir evvelki deyeri saxlayir, tarix ucun kafi deyil.

## 4. Eyni atributlu deyisiklik versiya yaratmir
- Secim: changes faylinda filial ve plani evvelki ile eyni olan 3 setir kecildi (`SKIP_NOOP = True`).
- Redd edilen: butun 41 setri yeni versiya kimi yazmaq.
- Sebeb: hec ne deyismeyen versiya hec bir sorgunun neticesini deyismir, yalniz `dim_person`-u 838 yox, 841 setir edir.

## 5. DuckDB, DENSE_RANK ve gelir fakt cedvelde
- Secim: DuckDB (fayl bazasi, server lazim deyil), b sorgusunda DENSE_RANK, `revenue = quantity x price` yuklemede hesablanib fakt cedvelinde saxlanir.
- Redd edilen: PostgreSQL (ayrica server qurasdirmaq), RANK, gelirin her sorguda hesablanmasi.
- Sebeb: lokal test bazasi ve tekrar yaratma asandir; DENSE_RANK sira nomrelerini atlamir; gelir fakt cedvelinde olanda sorgular `SUM(revenue)` ile sade qalir.

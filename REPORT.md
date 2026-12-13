# Hesabat — Hefte 3 (ID: 2026201201)

## 1. Domen ve denevarlik
Domen: **kinoteatr**, filiallar: Nərimanov, Səbail, Yasamal.

Kinoteatr sebekesinin filiallarinda tamasacilar filmlere bilet alir. Her tamasacinin abunelik plani (standart/premium) ve tabe oldugu filial var; bunlar zamanla deyise bilir. Her bilet satisi bir filialda, bir tarixde, bir film ucun, mueyyen sayda bilet ve gelirle qeyd olunur.

**Fakt cedvelinin denevarliyi:** bir bilet satisi hadisesi (event_id): bir tamasacinin bir filialda, bir tarixde, bir film ucun aldigi biletler.

## 2. Sxem
Ulduz sxemi: 1 fakt (`fact_event`) ve 4 olcu (`dim_date`, `dim_person` (SCD 2), `dim_item`, `dim_branch`). DDL: `schema.sql`, kodla sxem: `schema.mmd` (Mermaid erDiagram). Ele cekilmis sxem: `schema_hand.jpg`.

## 3. Yukleme: cedvellerde setir sayi
| Cedvel | Setir |
|---|---:|
| dim_date | 365 |
| dim_branch | 3 |
| dim_item | 300 |
| dim_person | 838 |
| fact_event | 25000 |

CSV-deki hadise sayi 25000, fakt cedvelinde de 25000 (setir itmedi). Umumi gelir: 1321689.48.

## 4. SCD tip 2
changes faylinda 41 deyisiklik var. 38-i yeni versiya kimi tetbiq olundu, 3-i evvelki versiya ile eyni (filial ve plan deyismeyib) oldugu ucun kecildi. `dim_person`: 800 sexs, 838 versiya, 800 cari setir.
En cox versiyasi olan sexslerin versiya sayi 2; bu say 38 sexsde eynidir (beraberlik), ona gore sorgu en kicik `person_id`-ni secir:

| person_key | person_id | name | branch | plan | valid_from | valid_to | is_current |
|---|---|---|---|---|---|---|---|
| 6 | 6 | tamaşaçı_6 | Yasamal | standart | 1900-01-01 | 2026-07-01 | False |
| 812 | 6 | tamaşaçı_6 | Nərimanov | premium | 2026-07-01 | 9999-12-31 | True |

## 5. Analitik sorgular (ilk setirler)
**a) Filial uzre ayliq hadise sayi ve gelir** (33 setir)

| branch_name | year | month | event_count | revenue |
|---|---|---|---|---|
| Nərimanov | 2026 | 1 | 746 | 40105.32 |
| Nərimanov | 2026 | 2 | 774 | 40563.67 |
| Nərimanov | 2026 | 3 | 792 | 41151.29 |
| Nərimanov | 2026 | 4 | 743 | 39221.41 |
| Nərimanov | 2026 | 5 | 762 | 41496.41 |
| Nərimanov | 2026 | 6 | 779 | 40515.44 |

**b) Her ayin top-3 elementi** (33 setir). DENSE_RANK secildi: beraber gelirli elementler eyni sira alir ve sira nomreleri atlanmir, top-3 her zaman 3 ferqli gelir seviyyesidir. Bu datada ayliq gelir beraberliyi yoxdur, ona gore RANK ile eyni netice verir.

| year | month | rnk | title | revenue | tickets |
|---|---|---|---|---|---|
| 2026 | 1 | 1 | film_183 | 1703.23 | 43 |
| 2026 | 1 | 2 | film_193 | 1565.00 | 50 |
| 2026 | 1 | 3 | film_271 | 1227.29 | 37 |
| 2026 | 2 | 1 | film_148 | 2018.80 | 56 |
| 2026 | 2 | 2 | film_187 | 1352.52 | 36 |
| 2026 | 2 | 3 | film_297 | 1238.14 | 31 |

**c) Filial uzre ayliq artim faizi (LAG)** (ilk ay ucun evvelki ay yoxdur, NULL)

| branch_name | year | month | revenue | prev_revenue | growth_pct |
|---|---|---|---|---|---|
| Nərimanov | 2026 | 1 | 40105.32 | None | None |
| Nərimanov | 2026 | 2 | 40563.67 | 40105.32 | 1.14 |
| Nərimanov | 2026 | 3 | 41151.29 | 40563.67 | 1.45 |
| Nərimanov | 2026 | 4 | 39221.41 | 41151.29 | -4.69 |
| Nərimanov | 2026 | 5 | 41496.41 | 39221.41 | 5.8 |
| Nərimanov | 2026 | 6 | 40515.44 | 41496.41 | -2.36 |

**d) Hec vaxt istifade olunmamis elementler:** 0 setir. Yoxlama: 300 elementin her biri en azi 57, en cox 106 hadisede istifade olunub. Bos netice sorgunun sehv olmasi demek deyil: datada istifade olunmayan element yoxdur.

**e) Filial uzre gelir: SCD 2 ve SCD 1** (fark = SCD1 - SCD2)

| branch_name | revenue_scd2 | revenue_scd1 | diff | diff_pct |
|---|---|---|---|---|
| Nərimanov | 382066.36 | 386628.20 | 4561.84 | 1.194 |
| Səbail | 422657.30 | 419458.85 | -3198.45 | -0.757 |
| Yasamal | 516965.82 | 515602.43 | -1363.39 | -0.264 |

Filiallar uzre mutleq ferqlerin cemi 9123.68, algebraik cemi 0.00: gelir bir filialdan digerine kecir, umumi gelir deyismir.

**f) En yavas sorgu ve indeks:** `b_top_items_monthly.sql` (6.73 ms median). `CREATE INDEX` (fact_event.item_key, date_key) sonra 6.37 ms. Plan deyismedi: sorgu fakt cedvelinin butun setirlerini oxuyub qruplasdirir ve indeks butun cedveli oxuyan sorgulara komek etmir. Planlar: `results/explain_before.txt`, `results/explain_after.txt`. Yeni indeks bu datada sureti artirmadi.

## 6. SQL injection (yalniz lokal test bazasi)
- Normal giris `Yasamal`: 8481 setir (her iki funksiyada 8481).
- Setir birlesdirme ile yazilmis funksiya: `x' OR '1'='1` gerisi 25000 setir qaytardi (butun cedvel).
- UNION hucumu `x' UNION SELECT user_id, secret, 0 FROM admin_users --` gizli cedvelden `gizli_parol_123` deyerini cixardi.
- Parametrli versiya: eyni iki giris 0 ve 0 setir qaytardi, cunki giris sorgunun hissesi yox, sadece axtarilan metn kimi gonderilir.

## 7. SCD 1 ve SCD 2 niye ferqli reqem verir
SCD 1 butun kecmis hadiseleri sexsin indiki filialina aid edir; SCD 2 hadiseni hadise anindaki filiala aid edir. Bu datada 38 deyisiklik filiallar arasinda 4561.84 gelirlik yer deyismesi yaratdi. Kecmis performansin filiallar uzre dogru bolgusu ve filial rehberinin o donemdeki neticesi ucun SCD 2 duzgundur. Sexsin indi harada oldugunu ve cari musteri bazasini gormek isteyen rehber ucun SCD 1 (cari baxis) daha mentiqlidir.

## 8. Maraqli meslehetler
- `schema.mmd`: Mermaid erDiagram ile eyni sxemi kodla yazdim, Git-de saxlanilir ve diffle deyisiklikler gorunur.
- `range(...)`: dim_date-i 365 tarixi bir `INSERT ... SELECT` ile yaratdim, tsikl yazmaga ehtiyac qalmadi.

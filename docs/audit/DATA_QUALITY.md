# Korpus sifati · 2026-yil 11-dekabr

**656 515 ta manba qatori tekshirildi.** Uzumning 352 151 qatorida 235 054 ta aynan noyob matn topildi. Ijobiy hamda salbiy reytingga ega bir xil matn guruhlariga 79 363 qator to‘g‘ri keladi. Shu sababli ratingni matn uchun yakuniy haqiqat deb ishlatish klasslar va test natijasini buzishi mumkin. [Mashina o‘qiydigan profil](../../ml/reports/corpus-profile.json)

## Manba va hisob birligi

TSV UTF-8 BOM va sarlavha bilan o‘qildi. Har bir yozuvning manba ID’si tekshirildi. Parquet faylida native ID yo‘q, shu revision ichida 1 dan boshlanadigan qator tartibi ishlatildi. Dastlab ikkala faylning SHA-256 qiymati LFS manifestiga solishtirildi. Har bir manbada bitta train split bor. Audit shu fayllarning barcha qatorlarini qamrab oladi. [Fayllar va checksumlar](../../ml/configs/sources.json) · [Hisoblash kodi](../../scripts/audit.py)

| Tekshiruv | UzEDSA | Uzum |
|---|---:|---:|
| O‘qilgan qatorlar | 304 364 | 352 151 |
| Null yoki bo‘sh matn | 0 | 0 |
| Aynan bir xil matnning birinchisidan ortiq qatorlar | 0 | 117 097 |
| Normalizatsiyadan keyin ortiqcha qatorlar | 9 010 | 117 097 |
| Noyob normalizatsiyalangan kalit | 295 354 | 235 054 |
| Turli original label/rating uchragan guruh | 2 058 | 3 227 |
| Bu guruhlarga kirgan qatorlar | 4 116 | 99 639 |
| Xaritalashdan so‘ng turli sentimentli guruh | 2 058 | 1 139 |
| Shu konfliktli guruhlardagi barcha qatorlar | 4 116 | 79 363 |
| 1–3 belgili matn | 25 | 17 203 |
| Harf va raqamsiz matn | 40 | 1 368 |
| U+FFFD dekodlash belgisi | 0 | 0 |
| Email yoki +998 telefon andozasi uchragan qator | 53 | 0 |
| Uzunlik p50 / p90 / p99 / max, belgi | 50 / 145 / 427 / 9 683 | 26 / 88 / 213 / 2 824 |

Asl matn tengligi manba maydonining o‘qilgan Unicode qiymati bo‘yicha tekshirildi. Guruh kaliti NFC, so‘z ichidagi apostroflar, whitespace va casefold bilan hisoblandi. Emoji, inkor va punktuatsiya kalitda qoldi. Casefold faqat guruhlashga tegishli. Uzumda fair konflikt aniqlashda ovoz bermaydi, lekin konflikt topilgan guruhning umumiy qator soniga kiradi. PII andozalari faqat screening uchun ishlatilgan. Boshqa telefon formatlari, manzil va ismlar inson tekshiruvida ham ko‘riladi.

## Labellar va domenlar

| UzEDSA polarity | Qator | Uzum rating | Qator | Uzum uchun dastlabki qaror |
|---|---:|---|---:|---|
| POS | 134 377 | excellent | 252 538 | POS, rating-proxy |
| NEG | 67 597 | good | 18 337 | POS, rating-proxy |
| NEU | 98 382 | fair | 15 801 | Tekshiruvga |
| MIX | 4 008 | poor | 12 927 | NEG, rating-proxy |
| | | very poor | 52 548 | NEG, rating-proxy |

UzEDSAda MIX saqlanadi va uch klassli ta’lim to‘plamidan chiqariladi. Uzumda auditdan oldin 270 875 ta taxminiy POS va 65 475 ta taxminiy NEG bor. Korpusga haqiqiy neutral namuna qo‘shish uchun annotator matnda baholovchi munosabat yo‘qligini tasdiqlaydi.

| UzEDSA domeni | Qator | UzEDSA domeni | Qator |
|---|---:|---|---:|
| general | 198 438 | personal | 34 071 |
| news | 28 858 | tech | 10 956 |
| med | 7 455 | edu | 7 163 |
| transport | 6 505 | service | 5 911 |
| marketing | 5 007 | | |

General ulushi 65,2%. Kichik domenlar bo‘yicha test soni va har klass recall’i alohida berilishi kerak. Uzum uchun e-commerce domeni audit tomonidan manba darajasida qo‘yildi. Manbada mahsulot toifasi yoki sharh sanasi yo‘q. [UzEDSA kartasi](https://huggingface.co/datasets/uznlp-uz/UzEDSA/blob/125e5baf148957ea78fe66a66ef4e83a91f6654b/README.md) · [Uzum kartasi](https://huggingface.co/datasets/risqaliyevds/uzbek-sentiment-analysis/blob/fedc41d40ece1062e9ad026a35a065fb07ef08ba/README.md)

| Sirt yozuvi | UzEDSA | Uzum |
|---|---:|---:|
| Lotin | 156 881 | 348 590 |
| Kirill | 144 144 | 1 |
| Aralash | 2 875 | 1 159 |
| Aniqlanmagan | 464 | 2 401 |

Bu sirt tekshiruvi lotin/kirill Unicode diapazonlariga tayangan. Bitta ruscha so‘z lotinda yozilishi ham mumkin. Tilni baholash alohida bosqichda amalga oshiriladi.

## Manbalar orasidagi o‘xshashlik

Ikkala manba bo‘yicha 530 170 noyob bo‘sh bo‘lmagan kalit topildi. **238 kalit ikkala manbada bor**. Ularga UzEDSAda 258, Uzumda 35 542 qator kiradi. Faqat manba nomi bo‘yicha train/testni ajratish bu matnlarni izolyatsiya qila olmaydi.

Yaqin takrorlar uchun uzunligi kamida 20 belgili noyob kalitlar birgalikda saralandi. Qo‘shni ikkita kalitning normallangan Levenshtein o‘xshashligi kamida 0,90 bo‘lsa, juftlik nomzod sifatida belgilandi. 11 560 nomzod topildi. UzEDSA ichida 9 715, Uzum ichida 1 820, manbalar orasida 30 juftlik bor. Bir kalit ikki manbada ham mavjud bo‘lsa, toifalar kesishadi. Bu usul leksik tartibda yonma-yon kelmagan nusxalarni o‘tkazib yuboradi. Keyingi splitda character-shingle nomzodlari ham tekshiriladi. Juftlikni bitta guruhda saqlash mumkin, ammo labelni nusxalashdan oldin inkor va sonlarning ma’noga ta’siri tekshiriladi.

## Rating va matnni solishtirish

Seed 42 bilan har bir original label/ratingdan 8 tadan, jami 72 ta bo‘sh bo‘lmagan qator reservoir sampling orqali tanlandi. Quyidagilar matnni o‘qib bajarilgan dastlabki **AI skriningi**. ID UzEDSA uchun №, Uzum uchun pinned Parquet’dagi qator tartibi. Mazmun qayta bayon qilindi.

| Manba va qator | Manba belgisi | Skrining qarori |
|---|---|---|
| Uzum 256282, 132369, 291370 | fair | Uchalasida ham maqtov bor. POS uchun tekshirish. |
| Uzum 24659, 278649 | fair | Biri to‘kilgan tovarni, ikkinchisi va’dadan qisqa batareya muddatini tasvirlaydi. NEG uchun tekshirish. |
| Uzum 265170 | fair | Mahsulot yoqqan, sotuvchi savolga javob bermagan. MIX uchun tekshirish. |
| Uzum 161959, 174547 | fair | O‘rtacha ishlash va o‘lcham haqidagi izohlarda kutilgan natija noaniq. Qo‘shimcha kontekst kerak. |
| Uzum 120695 | excellent | Kim uchun olingani aytilgan, mahsulot bahosi matnda ochiq ifodalanmagan. |
| Uzum 18761, 263560 | poor, very poor | Umumiy ishlashga ijobiy, batareyaga salbiy fikr birga kelgan. |
| UzEDSA 145475 | POS | Film maqtalgan, ayrim joylarida ovoz yo‘qligi ham aytilgan. MIX nomzodi. |
| UzEDSA 268252, 304052 | NEG | Qayta tinglash va ta’sirli qo‘shiq haqida ijobiy signallar bor. |
| UzEDSA 29767 | MIX | Ovqat maqtalgan va xizmat tanqid qilingan. MIX saqlanadi. |

Stratalarning ulushi ataylab teng olingan. Bu misollardan butun korpus uchun xato foizi chiqarilmaydi. Lokal qayta hisoblanganda tanlangan qatorlar ml/data/interim/screening-sample.csv fayliga tushadi. Gold to‘plamiga mustaqil inson annotatsiyasi va group isolation tekshiruvidan o‘tgan yozuvlargina kiradi. [Keyingi pipeline va qabul mezonlari](../DATA_DICTIONARY.md)

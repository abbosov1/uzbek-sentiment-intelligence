# Korpus shartnomasi · v001

Bu v001 korpusining yozuv shartnomasi. Amaldagi fayllar, guruhlash algoritmi va baholash to‘plami [dataset kartasida](DATASET_CARD.md) tavsiflangan. Raw fayllar auditning o‘zida ham o‘zgarmaydi. Jadval grain’i — bitta manba snapshotidagi bitta yozuv. Bir xil matnli ikki yozuvda record_id turlicha, group_id esa bir xil bo‘lishi mumkin.

| Maydon | Tip va cheklov | Hosil bo‘lishi |
|---|---|---|
| record_id | UUID, unique | UUIDv5, NAMESPACE_URL va manbaning revisionli resolve URL’i + #row=source_row_id. |
| source, source_revision, source_row_id | string, required | Registry nomi, immutable commit va UzEDSA № yoki Parquet ichidagi 1-based tartib. Uchtasi birgalikda unique. |
| text_original | UTF-8 text | Snapshotdan o‘qilgan qiymat. Uzum uchun bu normalized_review_text. Raw nusxaga kirish cheklangan. |
| text_normalized | UTF-8 text | Alohida model inputi. Bo‘sh yoki yaroqsiz qator train uchun eligible bo‘la olmaydi. |
| source_label | string | Original Polarity yoki rating. Tahrir tarixi bilan birga saqlanadi. |
| sentiment_label | POS / NEG / NEU / MIX yoki null | V001 mapping yoki tekshirilgan inson qarori. Tekshirilmagan fair uchun null. |
| domain | enum | general, personal, news, tech, med, edu, transport, service, marketing, e-commerce. Yangi domen registry versiyasi bilan qo‘shiladi. |
| language, script | enum | uz / ru / mixed / other / unknown hamda latin / cyrillic / mixed / undetermined. Script asl matnga tegishli. |
| labeling_method | existing / rating / human | Provenance. Human qarori annotation history bilan bog‘lanadi. |
| label_confidence | float [0,1] yoki null | Manba yoki tekshiruvchi mazmunli asos keltirgandagina to‘ldiriladi. Model ehtimolligi boshqa jadvalga yoziladi. |
| group_id, is_duplicate | string, boolean | Global guruh va uning tanlangan vakilidan tashqari nusxalar. Guruh a’zoligi splitdan oldin belgilanadi. |
| review_status | pending / eligible / excluded | Konflikt, noaniqlik va PII auditida pending. MIX uchun uch klassli eligibility excluded. |
| split | train / validation / test yoki null | Eligible vakillarga guruh darajasida. Gold test guruhlari oldindan rezerv qilinadi. |
| license, created_at | string, UTC timestamp | Manba litsenziyasi va sobit reliz vaqti. Sharhning yozilgan sanasi boshqa maydon bo‘lib, manbada mavjud bo‘lgandagina olinadi. |

JSON Schema required fieldlar, enumlar, fair mapping va split eligibility’ni tekshiradi. Cross-row uniqueness va cross-split group isolation release tekshiruvlarida bajariladi. [Validatsiya sxemasi](../ml/configs/record.schema.json)

## Dastlabki loyiha protokoli

1. **Raw.** Manifestdagi commitga bog‘langan artefaktni vaqtinchalik faylga olish. Hajm va SHA-256 mos bo‘lsa raw/ ichida yakuniy nomga ko‘chirish. Fayl mavjud bo‘lsa checksumni tekshirish.
2. **Cleaned.** Encoding va parser sxemasini tekshirish. Bo‘sh qatorlarni sabab bilan karantinga o‘tkazish. Asl matnni saqlab, NFC, whitespace va kontekstli apostrof normalizatsiyasini qo‘llash. Model uchun katta-kichik harf, emoji, inkor va takroriy undov saqlanadi. PII flag va redaction sababini alohida yuritish.
3. **Til va yozuv.** Original scriptni aniqlash. O‘zbek kirill matni uchun Fitrat bilan tayyorlangan lotin varianti alohida saqlanadi. Ruscha, til aralash yoki detektor noaniq holatlarni reviewga berish. Production qoidasi validatsiya namunasi bilan tekshiriladi.
4. **Labeled.** UzEDSA polarity’sini saqlash. Uzum good/excellent → POS, poor/very poor → NEG. Fair → null + pending. Annotator matnga qarab POS/NEG/NEU/MIX tanlashi yoki uncertain sababi bilan pending qoldirishi mumkin. Bir guruh ichida qarama-qarshi labellar bo‘lsa, butun guruh reviewga tushadi. MIX faqat maxsus auditda qoladi.
5. **Guruhlash.** Manbalarni birga indekslash. Exact kalitlardan tashqari transliteratsiya variantlari va character shingle bo‘yicha yaqin nomzodlarni izlash. Tasdiqlangan bog‘lanishlarning connected component’i bitta group_id oladi. Record ID’lari hamda rad etilgan juftlik sabablari manifestda qoladi.
6. **Gold.** Source × domain × label × script bo‘yicha 1 500–2 000 mustaqil tekshirilgan namuna maqsad qilinadi. Dastlab annotator matnni rating va model predictionsiz ko‘radi. Ikki annotator bo‘lsa kelishmovchiliklar uchinchi qarorga chiqadi, agreement adjudicationdan oldin o‘lchanadi. Bitta annotator ishlasa annotatorlar soni ochiq yoziladi. Gold guruhlari va yaqin nusxalari trainingdan oldin rezerv qilinadi.
7. **Split.** Group bo‘yicha 80/10/10 ni nishonga olish. Sinf, manba va domen ulushlari nazorat qilinadi. Konfliktli va pending guruhlar chetga olinadi. Har bir split uchun real hajm va ulush yoziladi. Source holdout tajribasida boshqa manba bilan umumiy guruhlar ham holdout qilinadi. Tuning, calibration, abstention faqat validationda tanlanadi.
8. **Release.** dataset_v001 manifesti source revisions, checksumlar, preprocessing/mapping versiyasi, seed, kod revisioni, qatorlar soni, sinf × domen, chetlatish sabablari, split fayllari va ularning SHA-256 qiymatlarini saqlaydi. Raw, cleaned, labeled va gold joylashuvi mustaqil. Keyingi reliz yangi versiya oladi.

## Tekshiruv mezonlari

- Har bir hosila qator original snapshotdagi manzilga qayta bog‘lanadi. Manba, versiya va qator ID kombinatsiyasi takrorlanmaydi.
- Uch klass splitida faqat eligible, bo‘sh bo‘lmagan, takror uchun tanlangan vakil va POS/NEG/NEU label bo‘lishi mumkin. Tekshirilmagan fair yoki birorta MIX o‘tsa build to‘xtaydi.
- Train, validation, test orasida group_id kesishmasi bo‘sh. Yakuniy cross-split near-duplicate qidiruvi va tekshiruv protokoli release bilan saqlanadi.
- Mustaqil gold natijasi dataset/model versiyasi bilan beriladi. Tashqi baholash relizining manbalari va natijasi [hisobotda](../ml/reports/external-evaluation.json).

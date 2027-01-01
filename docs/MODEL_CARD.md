# Model card · usi-cpu-v002

Model o‘zbekcha mijoz fikrini NEG, NEU yoki POS sifatida baholaydi. U lotin va kirill matnlarini, 1–5 000 belgili kirishni qabul qiladi. Bashorat bilan uchta ehtimollik, eng yuqori ishonch va tekshiruv holati qaytadi. Ichki ish tartibida model sharhlarni saralash va umumiy tendensiyalarni ko‘rishga xizmat qiladi.

## Trening va tanlash

Bir xil 9 000 trening qatorida boshlang‘ich modellar solishtirildi. Uch transformerning oxirgi uchta encoder bloki va klassifikatsiya boshi ikki epoch o‘qitildi. Kalibratsiya 3 000 ta validatsiya qatorining yarmida o‘rganildi, qolgan yarmi tanlash uchun ishlatildi. Quyidagi ichki test hamma model uchun bitta 3 000 qatorlik to‘plam.

| Model | Validation Macro F1 | Test Macro F1 | Test accuracy |
|---|---:|---:|---:|
| Majority | 0.246 | 0.250 | 60.1% |
| Multinomial NB | 0.686 | 0.703 | 76.3% |
| TF-IDF + logistic | 0.719 | 0.731 | 78.9% |
| TF-IDF + Linear SVM | 0.725 | 0.716 | 77.9% |
| TahrirchiBERT | 0.716 | 0.719 | 77.4% |
| XLM-R base | 0.673 | 0.680 | 74.6% |
| mBERT | 0.685 | 0.668 | 73.3% |

Dastlabki v001 CPU relizi uchun 150 000 ta asl yozuvga 383 ta loyiha uchun yozilgan xizmatga oid kontrast misol qo‘shildi. Qo‘shilgan misollar treningda 6× vazn oldi. Kengaytirilgan treningda logistic va SVM validatsiyada mos ravishda 0.802 va 0.799 Macro F1 oldi. Shu asosda logistic tanlandi. Model so‘z 1–2 va belgi 3–5 n-grammalari uchun alohida hash maydonlarini, treningda hisoblangan IDF va kalibrlangan chiziqli ballarni ishlatadi. Model fayli NumPy formatida, yuklanganda checksum tekshiriladi. [V001 reliz taqqoslovi](../ml/reports/release-comparison.json) · [Model parametrlari](../ml/release/model.json)

V002 uchun barcha 379 321 trening yozuvi va 378 ta qo‘shimcha mualliflik misoli ishlatildi. Oddiy hamda klasslarga tenglashtirilgan vaznli logistic variantlar validatsiyada 0.824 va 0.821 Macro F1 oldi. Oddiy variant tanlandi. Avvalgi v001 validatsiyada 0.802 olgan. Trening va tanlashda tashqi test labellari ishlatilmadi. [V002 tajribasi](../ml/reports/upgrade-comparison.json)

## Reliz natijalari

| Baholash to‘plami | Qator | Accuracy | Macro F1 |
|---|---:|---:|---:|
| Ichki, guruhlar bo‘yicha ajratilgan | 3 000 | 86.73% | 0.832 |
| Tashqi, restoran | 900 | 63.44% | 0.625 |
| Tashqi, tibbiy xizmat | 900 | 55.56% | 0.549 |
| Tashqi, birgalikda | 1 800 | 59.50% | 0.588 |

Ichki testda recall salbiy klassda 0.797, neytralda 0.791 va ijobiyda 0.916. Tashqi testda 600 ta neytral misoldan 213 tasi va 600 ta salbiy misoldan 157 tasi ijobiy deb baholandi. Boshqa biznesga qo‘llashda ayniqsa haddan tashqari ijobiy natijalarni tekshirish kerak. [Ichki confusion matrix](../ml/release/model.json) · [Tashqi natijalar](../ml/reports/external-evaluation.json)

Eng yuqori ehtimollik 0.50 dan past bo‘lsa model inson tekshiruvini so‘raydi. Server ruscha, tili aniqlanmagan yoki yozuvi aralash matnga ham shu holatni qo‘yadi. Qarama-qarshilik bog‘lovchilari va ayrim inkor shakllari aniqlansa, shu sabab bilan inson tekshiruvi so‘raladi. Bu diagnostik belgilar va ularning izohi javobda saqlanadi. Ichki testda ECE 0.014, tashqi testda 0.132. Kinoya, imlo xatosi va inkorni o‘z ichiga olgan kichik mualliflik diagnostikasida imlo xatosi va inkorda 1/3, kinoyada 0/3 misol to‘g‘ri chiqdi. Mijoz noroziligiga oid individual qarorlar uchun asl matnni ko‘rib chiqing.

30 ta diagnostik misol 10 toifani qamrab oladi. Issiq CPU modeliga 150 ta yakka murojaatda p50 4.5 ms, p95 5.3 ms o‘lchandi. Ushbu o‘lchovga tarmoq va PostgreSQL yozuvi kirmaydi. [Diagnostika va ishlash tezligi](../ml/reports/robustness.json)

## Tashqi test xatolari va v003 dalil chegarasi (2027-01-01)

Quyidagi hisoblar avvalgi o‘zgarmagan hisobotlardan olingan; yangi inference, annotatsiya yoki trening bajarilmadi. V002 tashqi test 1 800 ta muvozanatli jumla-proksi misoli (har klass 600; restoran va tibbiy xizmat 900 tadan), bir xil aspekt baholari bo‘lgan inson annotatsiyalaridan tanlangan. Bu tabiiy mijozlar oqimidagi klass ulushi emas.

| Haqiqiy proksi klass | NEG bashorat | NEU bashorat | POS bashorat | Recall |
|---|---:|---:|---:|---:|
| NEG | 297 | 146 | 157 | 49.5% |
| NEU | 90 | 297 | 213 | 49.5% |
| POS | 50 | 73 | 477 | 79.5% |

Model POS deb baholagan 847/1 800 (47.06%) misoldan 370/847 (43.68%) aslida NEG yoki NEU proksi klassiga tegishli (157 + 213). Shikoyatlarni faqat POS deb baholanmagan qatorlar orqali izlash shu testdagi 157/600 haqiqiy salbiy misolni yo‘qotadi. Restoranda 571/900, tibbiy xizmatda 500/900 to‘g‘ri tasniflangan; bu ikki sohada yangi mijoz oqimi uchun kafolat emas.

Bir xil gold SHA-256 `e711e347d2d5c66e4b6162bc19211fa4cef606be0017cebb30097b413e9dc9f0` bilan v001 → v002 tashqi Macro F1 0.583379 → 0.588120 bo‘lgan, ammo NEU recall 297/600 bo‘lib qolgan, NEU precision 297/492 → 297/516 (60.37% → 57.56%), NEU F1 0.543956 → 0.532258. ECE (pastroq yaxshi) 0.120543 → 0.132341 va Brier 0.548142 → 0.557717 yomonlashgan. Ichki e-commerce bo‘limida 1 322/1 443 to‘g‘ri (91.61%), ammo Macro F1 0.600843; Uzum reytinglari faqat POS/NEG proksi sifatida xaritalangan va shu domenning klass supportlari hisobotda yo‘q. Bu haqiqiy uch klassli e-commerce sifati degani emas.

[O‘zgarmas v002 tashqi hisobot](https://github.com/abbosov1/uzbek-sentiment-intelligence/blob/8227191503dd88f2ea6e16ce7dcc341d6ac7e3e0/ml/reports/external-evaluation.json) · [v001 tashqi hisobot](https://github.com/abbosov1/uzbek-sentiment-intelligence/blob/8227191503dd88f2ea6e16ce7dcc341d6ac7e3e0/ml/archive/usi-cpu-v001/external-evaluation.json) · [Ichki test va domenlar](https://github.com/abbosov1/uzbek-sentiment-intelligence/blob/8227191503dd88f2ea6e16ce7dcc341d6ac7e3e0/ml/reports/upgrade-comparison.json)

Ixtiyoriy servis adapteri v003 (2 941 trening misoli, jumladan restoran sharhlari) manifestda 3 000 ichki misolda Macro F1 0.799325 va 1 800 tashqi servis misolida 0.738974 ko‘rsatadi; v002 manifestda mos ravishda 0.831650 va 0.588120. V003 servis baholashi README’da in-domain deb ta’riflangan. V003 manifestida review threshold 0.60, v002’da 0.50. Ushbu source revisionda v003 uchun klasslar/domenlar kesimidagi confusion va support, qator bo‘yicha bashorat/ehtimollik, gold checksum va mustaqil split/overlap dalili topilmadi. Bir xil qator soni bir xil qatorlarni, mustaqillikni yoki kalibratsiya yaxshilanganini isbotlamaydi. V003 umuman yaxshiroq yoki yomonroq, yoki NEG/NEU xatolari kamaygan degan xulosa qilinmaydi. [v003 manifest](https://github.com/abbosov1/uzbek-sentiment-intelligence/blob/8227191503dd88f2ea6e16ce7dcc341d6ac7e3e0/webapp/service/model.json) · [v002 manifest](https://github.com/abbosov1/uzbek-sentiment-intelligence/blob/8227191503dd88f2ea6e16ce7dcc341d6ac7e3e0/webapp/model.json) · [Servis modeli tavsifi](https://github.com/abbosov1/uzbek-sentiment-intelligence/blob/8227191503dd88f2ea6e16ce7dcc341d6ac7e3e0/webapp/README.md)

Keyingi qabul mezoni: foydalanish huquqi va kelib chiqishi tasdiqlangan haqiqiy o‘zbekcha jumlalarni ikki mustaqil inson model javoblarini ko‘rmasdan NEG/NEU/POS qilib belgilaydi; haqiqiy neytral hamda salbiy sharhlar va tibbiy/xizmat domenlari alohida qamrab olinadi. Kelishmovchiliklar oldindan belgilangan adjudikatsiya qoidasida saqlanadi va hal qilinadi; aralash/noaniq fikrlar majburan neytral qilinmaydi. Ikkala model trening/validatsiya bilan exact/near-overlap auditi, ID/guruhlar, litsenziya, domen/klass supportlari, annotator kelishuvi va gold checksum inference’dan oldin muzlatiladi. Bir xil test qatorlari bo‘yicha confusion, precision/recall/F1, ehtimolliklar asosida ECE/Brier va har model review thresholdida risk/coverage, juft natija farqlari chiqariladi. Oldindan ochilgan testda threshold yoki model sozlanmaydi; yangi nomzod alohida dev/validation’da tanlanadi. Rezervdagi 1 800 ichki nomzod hali inson belgilari kutayotgan yozuvlar, tayyor gold emas.

## Qayta o‘qitish

Repository ildizidan quyidagi buyruqlar bajariladi. Korpusni tayyorlash va modelni o‘qitish tayyor ilovani ishga tushirishdan mustaqil.

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r ml/requirements-replay.txt
.venv/bin/python -m scripts.fetch_sources
.venv/bin/python -m scripts.audit
.venv/bin/python -m scripts.build_corpus
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m scripts.train_classical
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m scripts.train_upgrade
cp ml/artifacts/usi-cpu-v002/{model.json,weights.npz} ml/release/
.venv/bin/python -m scripts.external_eval
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m scripts.robustness
```

V002 skripti natijani ml/artifacts/usi-cpu-v002 katalogiga yozadi. U v001 arxivi bilan validatsiyani taqqoslab, promotable maydonini hisobotga yozadi. Relizga o‘tkazishda tekshirilgan model.json va weights.npz juftligi birga ko‘chiriladi, so‘ng tashqi baholash va diagnostika faol relizda bajariladi. Eski model oldindan yaratilgan joblar uchun ml/archive/usi-cpu-v001 da saqlanadi.

Transformer tajribalari mustaqil virtual muhitdan ayni Parquet splitlarini o‘qiydi. Trening skripti model va tokenizerning belgilangan revisionini oladi. Natijada lokal model, tokenizer, kalibratsiya va JSON hisobot yaratiladi.

```bash
uv venv --python 3.12 .cache/research
uv pip install --python .cache/research/bin/python -r ml/requirements-transformer.txt
for model in tahrirchi xlmr mbert; do
  .cache/research/bin/python -m scripts.train_transformer "$model"
done
```

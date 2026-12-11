# Model card · usi-cpu-v001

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

CPU relizi uchun 150 000 ta asl yozuvga 383 ta loyiha uchun yozilgan xizmatga oid kontrast misol qo‘shildi. Qo‘shilgan misollar treningda 6× vazn oldi. Kengaytirilgan treningda logistic va SVM validatsiyada mos ravishda 0.802 va 0.799 Macro F1 oldi. Shu asosda logistic tanlandi. Model so‘z 1–2 va belgi 3–5 n-grammalari uchun alohida hash maydonlarini, treningda hisoblangan IDF va kalibrlangan chiziqli ballarni ishlatadi. Model fayli NumPy formatida, yuklanganda checksum tekshiriladi. [Reliz taqqoslovi](../ml/reports/release-comparison.json) · [Model parametrlari](../ml/release/model.json)

## Reliz natijalari

| Baholash to‘plami | Qator | Accuracy | Macro F1 |
|---|---:|---:|---:|
| Ichki, guruhlar bo‘yicha ajratilgan | 3 000 | 85.97% | 0.821 |
| Tashqi, restoran | 900 | 62.67% | 0.616 |
| Tashqi, tibbiy xizmat | 900 | 55.44% | 0.549 |
| Tashqi, birgalikda | 1 800 | 59.06% | 0.583 |

Ichki testda recall salbiy klassda 0.780, neytralda 0.781 va ijobiyda 0.912. Tashqi testda 600 ta neytral misoldan 224 tasi va 600 ta salbiy misoldan 186 tasi ijobiy deb baholandi. Boshqa biznesga qo‘llashda ayniqsa haddan tashqari ijobiy natijalarni tekshirish kerak. [Ichki confusion matrix](../ml/release/model.json) · [Tashqi natijalar](../ml/reports/external-evaluation.json)

Eng yuqori ehtimollik 0.50 dan past bo‘lsa model inson tekshiruvini so‘raydi. Server ruscha yoki yozuvi aniqlanmagan matnga ham shu holatni qo‘yadi. Ichki testda ECE 0.019, tashqi testda 0.121. Kinoya, imlo xatosi va inkorni o‘z ichiga olgan kichik mualliflik diagnostikasida ushbu uch guruhning har birida faqat 1/3 misol to‘g‘ri chiqdi. Mijoz noroziligiga oid individual qarorlar uchun asl matnni ko‘rib chiqing.

30 ta diagnostik misol 10 toifani qamrab oladi. Issiq CPU modeliga 150 ta yakka murojaatda p50 5.6 ms, p95 7.4 ms o‘lchandi. Ushbu o‘lchovga tarmoq va PostgreSQL yozuvi kirmaydi. [Diagnostika va ishlash tezligi](../ml/reports/robustness.json)

## Qayta o‘qitish

Repository ildizidan quyidagi buyruqlar bajariladi. Korpusni tayyorlash va modelni o‘qitish tayyor ilovani ishga tushirishdan mustaqil.

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r ml/requirements-replay.txt
.venv/bin/python -m scripts.fetch_sources
.venv/bin/python -m scripts.audit
.venv/bin/python -m scripts.build_corpus
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m scripts.train_classical
.venv/bin/python -m scripts.external_eval
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m scripts.robustness
```

Transformer tajribalari mustaqil virtual muhitdan ayni Parquet splitlarini o‘qiydi. Trening skripti model va tokenizerning belgilangan revisionini oladi. Natijada lokal model, tokenizer, kalibratsiya va JSON hisobot yaratiladi.

```bash
uv venv --python 3.12 .cache/research
uv pip install --python .cache/research/bin/python -r ml/requirements-transformer.txt
for model in tahrirchi xlmr mbert; do
  .cache/research/bin/python -m scripts.train_transformer "$model"
done
```

# Avvalgi tajribadan nimalarni olib o‘tamiz?

Tekshiruv obyekti — Abbos8/nlp-learning-projects, ed82e07. Cell raqamlari fayldagi tartib bo‘yicha 1 dan sanalgan. [Manba](https://github.com/Abbos8/nlp-learning-projects/tree/ed82e07814a2a4881626ef20c20e9a5ca8de5c91)

| Fayl va cell | Kuzatuv | Qaror |
|---|---|---|
| 01, 1–3 | mBERT va Tahrirchi tokenizeri bir gapda ko‘rilgan. 3-celldagi mBERT taqqoslash natijasi literal ro‘yxat va son shaklida. | Bir xil input uchun ikkala tokenizer natijasini ayni run ichida hisoblash. |
| 01, 4–5 | Mask token topilib, fill-mask pipeline chaqirilgan. README’dagi IMDB TF-IDF va 89,49% natijasining trening kodi ushbu revisionda yo‘q. | Tokenizer diagnostikasi g‘oyasini olish. IMDB natijasini yangi benchmarkga kiritish uchun dalil yetishmaydi. |
| 02, 1–4 | HF train split ikki marta o‘qiladi. Excellent/good → 1, very poor/poor → 0, qolganlari tashlanadi. | Pinned snapshotni bir marta o‘qish. Original rating, fair va MIX uchun alohida audit yo‘lini saqlash. |
| 02, 5–6 | Har klassdan 8 000 tadan, seed 42. Stratified 80/20 row split. | Tabiiy test taqsimotini saqlash, balancingni treningga cheklash, splitni duplicate guruhiga bog‘lash. |
| 02, 7–9 | 128 token, fixed padding, 2 chiqishli head, epoch 3, batch 16, LR 2e-5. Artifakt save strategy o‘chirilgan. | 128 boshlang‘ich uzunlik va Trainer yondashuvi qayta ishlatiladi. Uch klassli mapping, versioned config va validation checkpoint qo‘shiladi. |
| 02, 10–11 | Saqlangan outputda 3 200 test yozuvida accuracy 0,915. Binary confusion matrix qatorlari [1427, 173] va [99, 1501]. Test Trainer eval va yakuniy predict uchun berilgan. Mustaqil validation split yo‘q. | Saqlangan tarixiy o‘lchov. Yangi ishda Macro F1, har klass uchun recall, domenlar, calibration va gold test ishlatiladi. |
| 02, 12 | Ikki misolda softmax va argmax chiqariladi. | API uchun class ID, model versiyasi, validation asosida kalibrlangan confidence va NEEDS_REVIEW statusi saqlanadi. |
| requirements.txt | Asosiy paket nomlari bor, revision va versiyalar qulflanmagan. | Manba checksum, kutubxona versiyasi va tajriba manifestini run bilan saqlash. |

[Tokenizer notebooki](https://github.com/Abbos8/nlp-learning-projects/blob/ed82e07814a2a4881626ef20c20e9a5ca8de5c91/01_imdb_sentiment_analysis.ipynb) · [Fine-tuning notebooki](https://github.com/Abbos8/nlp-learning-projects/blob/ed82e07814a2a4881626ef20c20e9a5ca8de5c91/02_uzbek_llm_finetuning.ipynb)

## Splitni qayta hisoblash

Pinned Uzum snapshotida notebookdagi sample tartibi va seed bilan 12 800 train va 3 200 test qatori tiklandi. **652 test qatorining aynan o‘sha matni train ichida ham bor (20,375%).** Ular 239 ta umumiy normalizatsiya kalitiga tegishli. O‘lchov testdagi qatorlar ulushini bildiradi. Bundan accuracy necha punktga o‘zgarganini hisoblab bo‘lmaydi. Notebook dastlab ishlatilgan dataset revisionini yoki per-row split ID’larini saqlamagan, shuning uchun qayta hisoblash ko‘rsatilgan snapshotga tegishli. [Qayta hisoblash](../../scripts/replay_split.py) · [O‘lchovlar](../../ml/reports/previous-split.json)

## Fitrat va Tahrirchi tokenizeri

CPython 3.12 ostida Fitrat til detektori, transliteratsiya va so‘zlarga ajratish bosqichlari haqiqiy paket bilan ishga tushirildi. BPE subtoken ID’lari esa pinned tokenizer.json faylidan olindi. Maxsus tokenlar uzunlik hisobiga kirmaydi. Barcha diagnostika matnlari shu test uchun yozilgan.

| Sinov | Natija |
|---|---|
| Lotin va kirill | “Маҳсулот сифати зўр!” detektorda uz_cyr. Kirill matni to‘g‘ridan-to‘g‘ri 12 subtokenga bo‘lindi. Fitrat konvertatsiyasidan keyin lotin egizagi bilan bir xil 7 ID chiqdi. |
| Apostrof | So‘z ichida tekshirilgan yetti belgi bitta ID ketma-ketligiga keldi. “Judayam zoʼr!” ichidagi U+02BC uchun tokenizerning xom chiqishida 322, normalizatsiyadan keyin 264 kuzatildi. |
| Registr | GAZ va gaz uchun turli ID’lar chiqdi. Model inputida registr saqlanadi. |
| Inkor va hissiy belgilar | “Yo‘q, yaxshi emas!!! 😕” tayyorlangan matnda o‘z holida qoldi. |
| Rus va aralash yozuv | Ruscha misol rus, aralash misol oth deb topildi. Mixed sirt yozuvi alohida belgilanadi. Faqat kirill yozuvi va uz_cyr signali birga kelganda avtomatik transliteratsiya sinovdan o‘tdi. |

Bu sinov tokenizer mosligi haqida dalil beradi. Til detektorining umumiy aniqligi, sentiment sifati va transliteratsiyaning kam uchraydigan so‘zlardagi xatolari uchun mustaqil baholash kerak. So‘z oxiridagi noaniq apostroflar yoki zòr kabi diakritikali informal yozuvlar uchun o‘zgarish kiritish alohida sinovni talab qiladi. [Sinov kirishlari va natijalari](../../ml/reports/tokenizer-probe.json) · [Fitrat](https://github.com/tahrirchi/fitrat/tree/afb26f6aaf556a7c122b46e80552a26a7863ae70) · [TahrirchiBERT](https://huggingface.co/tahrirchi/tahrirchi-bert-base/tree/e9961825524fe3dfc2b7e73612a4f6c3b1cf0251)

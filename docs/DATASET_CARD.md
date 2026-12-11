# Dataset card · dataset_v001

Korpus o‘zbekcha matnga bitta ijobiy, salbiy yoki neytral baho berishni o‘rganish uchun tayyorlandi. Manba snapshotlari, SHA-256 va litsenziya qaydlari versiyalangan. UzEDSA 304 364 ta domenli matnni, Uzum 352 151 ta baholangan mijoz sharhini berdi. [Manbalar va mualliflar](audit/SOURCES.md) · [Snapshotlar](../ml/configs/sources.json)

| Bosqich | Yozuvlar |
|---|---:|
| Tekshirilgan jami | 656 515 |
| Uch klassga qabul qilingan vakil | 473 483 |
| Trening | 379 321 |
| Validatsiya | 46 880 |
| Ichki test | 45 482 |
| Alohida, ko‘r-ko‘rona tekshiruv uchun rezerv | 1 800 |

UzEDSA’dan POS, NEU va NEG olindi. Uzum’da excellent/good ijobiy, poor/very poor salbiy deb xaritalandi. 15 801 ta fair va 4 008 ta MIX qatori uch klassli treningdan chiqarildi. Konfliktli guruhlarga tegishli 84 144 ta qator va takroriy vakillarga tegishli yana 55 948 ta qator alohida belgilandi. Rating sharh matnining kayfiyatiga har doim ham mos tushmaydi. [To‘liq taqsimot](../ml/reports/dataset-v001.json)

Matnga NFC, kontekstga mos apostrof, whitespace normalizatsiyasi va telefon/email niqobi qo‘llandi. Fitrat til detektori va uzun satr uchun chiziqli kirill–lotin konvertori ishlaydi. Katta-kichik harfsiz kalitlar butun korpus bo‘ylab birlashtirildi. Kamida 20 belgili kalitlar to‘g‘ri va teskari saralab, qo‘shni nomzodlarda Levenshtein o‘xshashligi ≥0.90 bo‘lsa guruhlandi. Split guruh hashiga bog‘liq. Aniqlangan guruhlar orasida splitlararo kesishma nol. Yaqin nusxalarni qidirish taxminiy. [Pipeline](../scripts/build_corpus.py)

Splitlar Parquet’da, har bir faylning SHA-256 qiymati manifestda. Labeled jadval dastlabki guruh splitini saqlaydi. Test uchun yakuniy fayldan 1 800 ta ichki nomzod avval ajratilgan. Ular yangi inson annotatsiyasini kutadi. Labeled fayldagi created_at reliz uchun tayinlangan sobit vaqt. Raw, hosila matnlar va tashqi baholash fayllari lokal kataloglarda saqlanadi.

## Mustaqil baholash

UzABSA restoran sharhlari va UzMedSentiment v2 tibbiy xizmat sharhlaridan 900 tadan olindi. Har bir manbadan har bir klassga 300 tadan misol tanlandi. Bir matndagi annotatsiyalangan aspektlarning bahosi bir xil bo‘lganda u jumla uchun proksi sifatida ishlatildi. Bir-biriga mos kelmagan aspektlar va korpus bilan aniqlangan exact/near matchlar chiqarildi. Bu tanlov bozor sharhlarining tabiiy klass nisbatidan farq qiladi. [UzABSA maqolasi](https://aclanthology.org/2024.sigul-1.47/) · [UzMedSentiment v2](https://data.mendeley.com/datasets/6yrswp74pd/2) · [Baholash protokoli](../scripts/external_eval.py)

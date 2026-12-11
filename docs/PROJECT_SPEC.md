# **PROJECT MASTER SPECIFICATION**

# **Uzbek Sentiment Intelligence**

[AI Feedback Analyzer | Ventora](https://images.openai.com/static-rsc-4/N14xDy2wBWi4j314EpOtv2djjZYetGgTe2JAcoZ9cXdAikBu5vDrjpkJXwzUK6k0w5qsNdq2nn1qESbwVeYbJBkubE7X6tcyJvupWNtzZwIDomMJPfh9BZFUlz7K2Uyb0oJNyVKmiImwhNRofL9ytTu7G70JUmHkH4XT1VV3wSk?purpose=inline)

[ventora.cc](https://ventora.cc/cases/ai-feedback-analyzer?utm_source=chatgpt.com)

# **Uzbek Sentiment Intelligence**

**O‘zbek tilidagi matnlarni tushunuvchi, fikrlarni tasniflovchi va biznes uchun tahliliy ma’lumotlar beruvchi AI platforma.**

Machine Learning

Natural Language Processing

Full-stack SaaS

Portfolio Project 02

Project specification · Version 1.0 · 11 December 2026

Ushbu hujjat loyihaning asosiy texnik va mahsulot spetsifikatsiyasi hisoblanadi. Unda nima yaratishimiz, nima uchun yaratishimiz, qanday ishlashi, qaysi texnologiyalarni tanlashimiz, qaysi ochiq kodlardan foydalanishimiz va har bir bosqich qanday natija bilan yakunlanishi belgilanadi.

## **0. Loyiha haqida qisqacha**

**Asosiy g‘oya**

Foydalanuvchi o‘zbek tilidagi izoh, fikr, sharh yoki mijoz murojaatini tizimga beradi. AI ushbu matnni tahlil qiladi va uning umumiy sentimentini aniqlaydi.

Tizim uchta asosiy sentimentni ajratadi:

**Positive**

Ijobiy munosabat

**POS**

**Negative**

Salbiy munosabat

**NEG**

**Neutral**

Neytral munosabat

**NEU**

Masalan:

| Kiritilgan matn                                  | Kutiladigan sentiment  |
| ------------------------------------------------ | ---------------------- |
| Mahsulot sifati juda zo‘r ekan!                  | Positive               |
| Xizmatingizdan umuman mamnun emasman.            | Negative               |
| Bugun buyurtmam yetib keldi.                     | Neutral                |
| Sifati yaxshi, lekin yetkazib berish juda sekin. | Mixed / murakkab holat |

Muhim qaror: **Mixed alohida annotatsion kategoriya sifatida saqlanadi, uch klassli asosiy modelga avtomatik ravishda Neutral qilib qo‘shilmaydi.** Chunki ijobiy va salbiy munosabat birga kelishi oddiy neytrallik bilan bir xil emas.

## **0.1. Loyihaning asosiy maqsadlari**

1. O‘zbek tilidagi sentiment analysis uchun o‘z datasetimizni tayyorlash.
2. Mavjud o‘zbekcha va multilingual pretrained modellarni taqqoslash.
3. O‘z datasetimizda kamida bir nechta ML yondashuvini sinash.
4. Eng yaxshi modelni asoslangan eksperimentlar orqali tanlash.
5. Modelni real ishlaydigan backend API orqali taqdim etish.
6. Chiroyli, zamonaviy va to‘liq ishlaydigan web dashboard yaratish.
7. Katta hajmdagi izohlarni batch tarzida tahlil qilish.
8. Natijalardan biznesga foydali statistik ma’lumotlar olish.
9. Barcha eksperimentlarni takrorlash mumkin bo‘lgan shaklda hujjatlashtirish.

## **0.2. Kimlar foydalanadi?**

| Foydalanuvchi                    | Ehtiyoji                               |
| -------------------------------- | -------------------------------------- |
| E-commerce bizneslar             | Mahsulot sharhlarini tahlil qilish     |
| Kafe va restoranlar              | Mijoz fikrlarini o‘rganish             |
| Xizmat ko‘rsatuvchi kompaniyalar | Mijozlarning noroziligini aniqlash     |
| Marketing mutaxassislari         | Brend haqida fikrlarni kuzatish        |
| Data analyst                     | Katta hajmdagi matnlarni tahlil qilish |
| ML/NLP tadqiqotchilari           | Model va datasetni baholash            |

Asosiy e’tibor O‘zbekiston bozori va o‘zbek tilidagi matnlarga qaratiladi.

## **0.3. Mahsulotning yakuniy ko‘rinishi**

Bu loyiha ikkita mustaqil qiymatni birlashtiradi:

**ML research platform:** dataset, preprocessing, training, evaluation, model comparison va reproducibility.

**SaaS application:** foydalanuvchi interfeysi, authentication, matn tahlili, batch analysis, analytics, tarix va hisobotlar.

Portfolio uchun aynan shu kombinatsiya muhim. Faqat model yaratish boshqa, uni haqiqiy mahsulotga aylantirish boshqa.

# **1. Open-source strategiyasi**

Biz barcha kodni noldan yaratmaymiz. Lekin boshqa loyihaning natijasini o‘zimizniki sifatida ko‘rsatmaymiz. Har bir tashqi manba attribution va litsenziyasi bilan qayd etiladi.

## **1.1. Asosiy dataset manbalari**

[File:Hf-logo-without-title.svg - Wikimedia Commons](https://images.openai.com/static-rsc-4/X74NT2wQ6wZ0ivXgQzz3VIdled2VnY-gEWjPP7oE5hTiPuj4xAuSiNTVW6L3uTQDrHEE4Vus97clNlhmA4_s5X6JK4Ug39DuS8M2_MHDaSfA6PrwuitNfTqTqi55NKYS9Zy2cbQKwp71cXUviMoRFLLJCXictTthcE-m6emk-4k?purpose=inline)

**UzEDSA**

Asosiy dataset manbasi

# **304,364**

O‘zbekcha annotatsiyalangan namunalar

To‘qqizta domen, sentiment polarity, emotion, intensity, sarcasm va domen belgilari mavjud.

Litsenziya: CC BY 4.0 · [Dataset](https://huggingface.co/datasets/uznlp-uz/UzEDSA?utm_source=chatgpt.com)

[Uzum Market | Fast 1-Day Delivery for Your Family in Uzbekistan](https://images.openai.com/static-rsc-4/Xn5fqGqOG_mK34MuQi5sCbWhpcRDOlLk0TGMVt_R2L2_QO5aO9lrb9ohsg3OdOdTbsW5zh9MY_VLJS6oMo14PUHHCrnLnd6XvAzqHnlbJOEmtiN7X0psfnBqlOr4wKOHirFoTo_32BX8vfYfwjY8OjthL7hsBgSkA-w-131AAz8?purpose=inline)

**Uzum Market Sentiment Dataset**

E-commerce manbasi

# **352,151**

Mahsulot va xizmat sharhlari

Besh turdagi reyting: very poor, poor, fair, good, excellent.

Dataset kartasida MIT litsenziyasi · [Dataset](https://huggingface.co/datasets/risqaliyevds/uzbek-sentiment-analysis?utm_source=chatgpt.com)

[GitHub Vs. Bitbucket: Which Code Hosting Platform is Best? - Hatica](https://images.openai.com/static-rsc-4/h6nY0yf7JsEycY0Sx4mRb8nNKCcIcOBcXiDBB5zoyQB53kJfJ3b9fumZfym32-9QtI9bMIOfte8A4pxGn5j31kvTkB5L6rFXiUBQgJque7-Zjv7CR_c2oXmVt6Bh1m44flmqva6djfbFywIxlr_rYABjp8Znp5gQnvWf0wXwtYs?purpose=inline)

**Original Uzbek App Review Dataset**

Ilmiy tadqiqot va qo‘shimcha benchmark

Google Play ilovalari sharhlaridan tayyorlangan qo‘lda annotatsiyalangan ma’lumotlar. Tarixiy ilmiy manba sifatida foydali.

[GitHub repository](https://github.com/elmurod1202/uzbek-sentiment-analysis?utm_source=chatgpt.com)

UzEDSA'ning dataset kartasida sentiment uchun POS, NEG, NEU va MIX qiymatlari hamda qo‘shimcha annotatsiyalar berilgan.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://huggingface.co\&sz=32)

Datasets at Hugging Face+1

&#x20;Uzum ma’lumotlari esa beshta rating qiymatini o‘z ichiga oladi.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://huggingface.co\&sz=32)

Datasets at Hugging Face+1



**Muhim:** katta dataset mavjudligi uning barcha yozuvlari ideal labelga ega degani emas. Datasetlarni birlashtirishdan oldin taqsimot, takroriy yozuvlar, domenlar va label sifati tekshiriladi.

## **1.2. Tayyor modellar**

| Model                        | Loyihadagi vazifasi     |
| ---------------------------- | ----------------------- |
| TahrirchiBERT Base           | Asosiy o‘zbekcha model  |
| XLM-RoBERTa Base             | Multilingual comparison |
| mBERT                        | Multilingual comparison |
| TF-IDF + Logistic Regression | Classical baseline      |
| TF-IDF + Linear SVM          | Classical baseline      |

[TahrirchiBERT Base](https://huggingface.co/tahrirchi/tahrirchi-bert-base?utm_source=chatgpt.com) 110 million parametrli, lotin yozuvidagi o‘zbek matnlari uchun oldindan o‘qitilgan encoder modelidir. U tayyor sentiment classifier emas, shuning uchun sentiment uchun classification head qo‘shilib, qayta fine-tune qilinadi.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://huggingface.co\&sz=32)

Hugging Face+1



## **1.3. Tayyor kutubxona**

[**Tahrirchi Fitrat**](https://github.com/tahrirchi/fitrat?utm_source=chatgpt.com)

O‘zbek tilidagi tokenization, transliteration va language identification ishlarini yengillashtirish uchun ishlatiladi. U lotin va kirill yozuvlarini aniqlash va o‘zgartirish vositalariga ega.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://github.com\&sz=32)

GitHub+1



## **1.4. Koddan foydalanish siyosati**

| Tashqi manba                  | Nimani olamiz?                          | Nimani o‘zimiz qilamiz?            |
| ----------------------------- | --------------------------------------- | ---------------------------------- |
| UzEDSA                        | Raw dataset                             | Quality control, splits, benchmark |
| Uzum Dataset                  | Product reviews                         | Three-class label audit            |
| TahrirchiBERT                 | Pretrained weights                      | Fine-tuning                        |
| Fitrat                        | NLP utilities                           | Bizning preprocessing pipeline     |
| sant1x repo                   | Benchmark g‘oyasi va ayrim yondashuvlar | Kengroq evaluation                 |
| Sizning oldingi notebookingiz | Tajriba va boshlang‘ich kod             | Toza modular ML pipeline           |

[sant1x/uzbek-sentiment-analysis](https://github.com/sssplash6/uzbek-sentiment-analysis?utm_source=chatgpt.com) ham yaxshi benchmark namunasi. Unda klassik va transformer yondashuvlari taqqoslangan.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://github.com\&sz=32)

GitHub+1



**Qat’iy qoida:** tashqi kodni to‘g‘ridan-to‘g‘ri ko‘chirishdan oldin fayl darajasida ko‘rib chiqish, litsenziya tekshirish va kerakli joyda original muallifni ko‘rsatish shart.

# **2. Mahsulotning funksional spetsifikatsiyasi**

## **2.1. Asosiy modullar**

Platforma quyidagi 9 ta moduldan tashkil topadi:

| №  | Modul              | Asosiy vazifasi                        |
| -- | ------------------ | -------------------------------------- |
| 01 | Authentication     | Login, register, session               |
| 02 | Overview           | Umumiy analytics                       |
| 03 | Sentiment Analyzer | Bitta matnni tahlil qilish             |
| 04 | Batch Analysis     | CSV/XLSX fayl tahlili                  |
| 05 | Datasets           | Datasetlarni boshqarish                |
| 06 | Analytics          | Statistik va domen tahlili             |
| 07 | Reports            | Hisobot yaratish va eksport            |
| 08 | Model Lab          | Model metrikalari va versiyalari       |
| 09 | Settings           | Workspace va foydalanuvchi sozlamalari |

## **2.2. Foydalanuvchi rollari**

Dastlabki versiyada uchta rol bo‘ladi:

**Owner:** workspace yaratadi, foydalanuvchilarni boshqaradi, barcha ma’lumotlarni ko‘radi.

**Analyst:** izoh tahlil qiladi, dataset yuklaydi, hisobot tayyorlaydi.

**Viewer:** statistik ma’lumotlarni ko‘radi, lekin model yoki datasetni o‘zgartira olmaydi.

Barcha rollar server tomonida tekshiriladi. Frontenddagi yashirilgan tugma xavfsizlik nazorati hisoblanmaydi.

## **2.3. Foydalanuvchi yo‘li**

1. **Register / Login**

   Foydalanuvchi tizimga kiradi.
2. **Workspace yaratish**

   Masalan, My Business yoki My Research.
3. **Dashboard**

   Umumiy tahlil ko‘rsatkichlari bilan tanishadi.
4. **Matn yoki dataset yuklash**

   Bitta matn yoki katta CSV/XLSX.
5. **AI inference**

   Model sentiment va confidence qaytaradi.
6. **Analytics**

   Natijalar grafik va jadvallarda ko‘rsatiladi.
7. **Report export**

   Natijalar CSV, XLSX yoki PDF shaklida olinadi.

## **2.4. Mahsulotning asosiy use case'lari**

| Use case            | Kirish                  | Chiqish                      |
| ------------------- | ----------------------- | ---------------------------- |
| Single analysis     | Bitta matn              | 3 klass va confidence        |
| Batch analysis      | CSV/XLSX                | Har bir qatorga prediction   |
| Sentiment trend     | Sana oralig‘i           | Vaqt bo‘yicha o‘zgarish      |
| Domain analysis     | E-commerce yoki service | Domenlar bo‘yicha taqqoslash |
| Feedback correction | Model bashorati         | Inson tuzatgan label         |
| Model comparison    | Bir xil test set        | Metrikalar taqqoslash        |
| Report generation   | Filterlangan ma’lumot   | Eksport qilinadigan hisobot  |

# **3. Dataset Engineering**

Bu loyihaning eng muhim va eng ko‘p e’tibor talab qiladigan qismi.

Model sifati to‘g‘ridan-to‘g‘ri dataset sifati, label ishonchliligi va test strategiyasiga bog‘liq.

## **3.1. Dataset arxitekturasi**

Biz ma’lumotlarni to‘rtta qatlamga ajratamiz:

1. Raw: o‘zgartirilmagan manba.
2. Cleaned: tozalangan va standartlashtirilgan.
3. Labeled: sentiment label bir xil standartga keltirilgan.
4. Gold: inson tomonidan tekshirilgan, yuqori ishonchli test va audit ma’lumotlari.

Hech qachon raw datasetni tozalangan fayl bilan almashtirmaymiz.

## **3.2. Asosiy manbalarni birlashtirish**

**UzEDSA:**

- POS → positive.
- NEG → negative.
- NEU → neutral.
- MIX → alohida saqlanadi, asosiy uch klassli treningdan chiqariladi.

**Uzum:**

- Very poor → negative.
- Poor → negative.
- Excellent → positive.
- Good → positive.
- Fair → avtomatik neutral deb olinmaydi. Dastlab audit qilinadi, keyin aniq neytral holatlar ajratiladi.

Bu yerda eng katta xavf: rating va sentiment bir xil narsa emas. Masalan, mahsulotning sifati yaxshi bo‘lsa-yu, yetkazib berish yomon bo‘lsa, bitta reyting matnning barcha ma’nosini aks ettirmasligi mumkin.

## **3.3. Dataset maqsadlari**

PRIMARY CORPUS

# **300K–600K**

Tozalash va label auditdan keyin qoladigan namunalar soni uchun dastlabki maqsad. Bu kafolatlangan natija emas.

HUMAN-REVIEWED GOLD SET

# **1,500–2,000**

Mustaqil inson tekshiruvidan o‘tgan namuna maqsadi.

ADDITIONAL OWN-COLLECTED DATA

# **1,000–3,000**

Ruxsatli manbalardan yig‘iladigan o‘zimizning qo‘shimcha korpus.

Maqsadlar dataset auditidan keyin qayta ko‘rib chiqiladi. Bir-biriga mos kelmaydigan label'larni ko‘paytirish hajmni oshiradi, sifatni emas.

## **3.4. Dataset schema**

Har bir yozuv quyidagi ustunlarga ega bo‘ladi:

| Ustun            | Type      | Izoh                             |
| ---------------- | --------- | -------------------------------- |
| record_id        | UUID      | Unikal ID                        |
| text_original    | TEXT      | Original matn                    |
| text_normalized  | TEXT      | Normalizatsiyalangan matn        |
| sentiment_label  | ENUM      | POS / NEG / NEU / MIX            |
| source           | VARCHAR   | Ma’lumot manbasi                 |
| source_label     | VARCHAR   | Original label                   |
| domain           | VARCHAR   | E-commerce, service va boshqalar |
| language         | VARCHAR   | Uzbek / Russian / Mixed          |
| script           | VARCHAR   | Latin / Cyrillic / Mixed         |
| labeling_method  | VARCHAR   | Human / Rating / Existing        |
| label_confidence | FLOAT     | Annotatsiya ishonchliligi        |
| is_duplicate     | BOOLEAN   | Takroriy matn belgisi            |
| split            | ENUM      | Train / Validation / Test        |
| license          | VARCHAR   | Foydalanish sharti               |
| created_at       | TIMESTAMP | Kiritilgan vaqt                  |

Datasetning alohida versiyalari ham bo‘ladi:

`dataset_v001`, `dataset_v002`, `dataset_v003`.

Har bir versiya uchun source manifest, row count, label distribution va SHA-256 checksum saqlanadi.

## **3.5. Preprocessing pipeline**

1. Raw text ingestion
2. Encoding va format tekshiruvi
3. Empty/null yozuvlarni ajratish
4. Duplicate detection
5. Unicode normalization
6. Apostrophe variantlarini standartlashtirish
7. Latin / Cyrillic aniqlash
8. Language identification
9. PII va zararli ma’lumotlarni tekshirish
10. Label mapping va audit
11. Train / validation / test split
12. Final dataset validation

**Muhim preprocessing qoidalari:**

- Asl matn doimo saqlanadi.
- Modelga beriladigan matn alohida tayyorlanadi.
- Har doim lowercase qilinmaydi, chunki TahrirchiBERT case-sensitive.
- Emoji avtomatik o‘chirilmaydi.
- `!!!`, `???` singari belgilar sentiment uchun signal bo‘lishi mumkin.
- Inkor so‘zlari, masalan, `emas`, `yo‘q`, `umuman` saqlanadi.
- Matnning ma’nosini o‘zgartirishi mumkin bo‘lgan stopword removal asosiy pipeline'da qo‘llanmaydi.

**Apostrophe masalasi:**

O‘zbek matnlarida quyidagi variantlar uchrashi mumkin:

`'`, `’`, `‘`, `ʻ`, `ʼ`, \`\`\`

Bularni standartlashtirish mumkin, lekin o‘zgarishlar alohida test qilinadi. Chunki ba’zi variantlarni ko‘r-ko‘rona almashtirish imlo va tokenizatsiyaga salbiy ta’sir qilishi mumkin.

## **3.6. Labeling qoidalari**

Annotator uchun alohida qo‘llanma tayyorlanadi.

| Label    | Qoidasi                                   | Namuna                |
| -------- | ----------------------------------------- | --------------------- |
| Positive | Umumiy ijobiy munosabat                   | Juda sifatli va yoqdi |
| Negative | Umumiy salbiy munosabat                   | Umuman ishlamadi      |
| Neutral  | Aniq ijobiy yoki salbiy munosabat yo‘q    | Bugun buyurtma berdim |
| Mixed    | Bir matnda ijobiy va salbiy munosabat bor | Yaxshi, ammo qimmat   |

Qo‘shimcha qoidalar:

- Savol berish avtomatik ravishda Neutral bo‘lmaydi.
- Kinoya va sarkazm alohida murakkab holat sifatida qayd qilinadi.
- Juda qisqa matnlarda kontekst yetishmasligi mumkin.
- Faqat emoji bilan yozilgan matnlar alohida audit qilinadi.
- Ruscha-o‘zbekcha aralash gaplar o‘z holicha saqlanadi.
- Label bo‘yicha noaniqlik bo‘lsa, annotator majburan taxmin qilmaydi, `uncertain` belgisi qo‘yadi.

Agar ikkita annotator ishlasa, dastlab mustaqil belgilash, kelishmovchiliklarni uchinchi tekshiruvchi bilan hal qilish va Cohen's Kappa kabi inter-annotator agreement metrikasini hisoblash mumkin. Agar faqat o‘zingiz annotatsiya qilsangiz, buni multi-annotator validation deb ko‘rsatmaymiz.

## **3.7. Data leakage oldini olish**

Bu juda muhim.

Bir xil matn yoki uning deyarli bir xil nusxasi train va testga tushib qolsa, modelning baholash natijasi sun’iy yuqori chiqishi mumkin.

Shuning uchun:

- Exact duplicates olib tashlanadi.
- Near-duplicates tekshiriladi.
- Split qilishdan oldin group identifier yaratiladi.
- Manba va domenlar bo‘yicha alohida testlar tuziladi.
- Final test set trening davomida ishlatilmaydi.

Tavsiya etilgan split:

| Split      | Ulush |
| ---------- | ----- |
| Train      | 80%   |
| Validation | 10%   |
| Test       | 10%   |

Bu nisbat boshlang‘ich tanlov; source-aware va group-aware splitting bilan birgalikda qo‘llanadi.

# **4. Machine Learning Architecture**

Bu bo‘limda model qanday yaratilishi, o‘qitilishi, taqqoslanishi va yakuniy mahsulotga ulanishi belgilanadi.

## **4.1. Modelning vazifasi**

Model vazifasi:

\\[ f(\text{text}) \rightarrow \\{P\_{POS},P\_{NEG},P\_{NEU}\\} \\]

Ya’ni kiritilgan matn bo‘yicha uchta ehtimollik qiymati hisoblanadi.

Masalan:

\<box border radius="lg" padding={3} gap={3}>\
&#x20; \*\*Kiritilgan matn\*\*\


"Mahsulot sifati yaxshi, lekin yetkazib berish juda sekin."\
\<divider color="subtle"/>\
**Model natijasi**\
{#each [{label:"Positive",v:0.22,color:"#16A34A"},{label:"Negative",v:0.70,color:"#DC6262"},{label:"Neutral",v:0.08,color:"#8993A5"}] as x}\
\<box gap={1}>\
\<row justify="between">\
**{x.label}**\
\<text tabularNums weight="semibold">{Math.round(x.v\*100)}%\</text>\
\</row>\
\<box background="surface-tertiary" radius="full" height="9px" clip>\
\<box background={x.color} height="9px" width={`$DIL0%`} radius="full"/>\
\</box>\
\</box>\
{/each}

&#x20; \<caption color="secondary">Bu faqat interfeys uchun namunaviy ko‘rsatkich, real model bashorati emas.\</caption>\
\</box>\


Yuqoridagi murakkab matn aslida Mixed bo‘lishi mumkin. Uch klassli model esa qaysi munosabat ustunligini aniqlashi kerak. Shu sababli alohida Mixed audit datasetimiz bo‘ladi va bunday matnlardagi xatolar alohida hisoblanadi.

## **4.2. Model benchmarking**

Biz bitta model bilan cheklanmaymiz.

| Experiment | Model                        | Maqsad                     |
| ---------- | ---------------------------- | -------------------------- |
| EXP-001    | Majority baseline            | Minimal taqqoslash nuqtasi |
| EXP-002    | TF-IDF + Logistic Regression | Classical baseline         |
| EXP-003    | TF-IDF + Linear SVM          | Classical comparison       |
| EXP-004    | TahrirchiBERT                | Uzbek-specific fine-tuning |
| EXP-005    | XLM-RoBERTa                  | Cross-lingual comparison   |
| EXP-006    | mBERT                        | Multilingual comparison    |

Barcha tajribalar bir xil dataset versiyasi va bir xil test protokolida baholanadi.

### **Classical ML**

Birinchi navbatda:

- TF-IDF word n-grams.
- TF-IDF character n-grams.
- Logistic Regression.
- Linear SVM.

Word n-grams so‘zlarni, character n-grams esa yozuv variantlari va imlo xususiyatlarini o‘rganishga yordam berishi mumkin.

### **Transformer fine-tuning**

Asosiy experiment TahrirchiBERT orqali amalga oshiriladi.

Modelga classification head qo‘shiladi:

- Input: tokenized Uzbek text.
- Encoder: pretrained TahrirchiBERT.
- Classification head: 3 output neurons.
- Output: POS, NEG, NEU.

Boshlang‘ich hyperparameter qiymatlari:

| Parameter               | Boshlang‘ich qiymat |
| ----------------------- | ------------------- |
| Learning rate           | 2e-5                |
| Epochs                  | 3                   |
| Batch size              | 16                  |
| Maximum sequence length | 128                 |
| Weight decay            | 0.01                |
| Warmup ratio            | 0.1                 |
| Optimizer               | AdamW               |
| Scheduler               | Linear              |

Bular tayyor yakuniy qiymatlar emas. GPU xotirasi, validation natijalari va training stability asosida optimallashtiriladi.

Sequence length 128 bilan boshlaymiz. Keyin 256 qiymatini ham sinab ko‘rib, uzun izohlarda foyda bor-yo‘qligini tekshiramiz.

### **Class imbalance**

Datasetda klasslar soni teng bo‘lmasligi mumkin.

Yechimlar:

- Class weights.
- Weighted sampling.
- Focal loss, zarurat bo‘lsa.
- Stratified splitting.
- Macro F1 asosidagi model tanlash.

Balanslash maqsadida test ma’lumotlarini o‘zgartirmaymiz. Test real taqsimotni ham aks ettirishi kerak.

## **4.3. Model evaluation**

Faqat Accuracy bilan cheklanmaymiz.

| Metric            | Nimani ko‘rsatadi?                            |
| ----------------- | --------------------------------------------- |
| Accuracy          | Umumiy to‘g‘ri bashorat                       |
| Precision         | Ijobiy deb topilgan natijalarning aniqligi    |
| Recall            | Haqiqiy klass yozuvlarining topilish darajasi |
| F1-score          | Precision va Recall muvozanati                |
| Macro F1          | Har bir klassga teng ahamiyat                 |
| Weighted F1       | Klasslar hajmini hisobga olgan F1             |
| Balanced Accuracy | Klasslar bo‘yicha muvozanat                   |
| Confusion Matrix  | Qaysi klass qaysi klass bilan adashgani       |

Qo‘shimcha tekshiruvlar:

- Calibration va ECE.
- Brier score.
- Prediction latency.
- Batch throughput.
- Model size.
- CPU/GPU inference farqi.

**Asosiy modelni tanlash mezoni:** Macro F1, har bir klassning Recall ko‘rsatkichi, gold set natijasi va domenlararo generalization. Eng katta Accuracy ko‘rsatgan model avtomatik g‘olib bo‘lmaydi.

## **4.4. Robustness testing**

O‘zbek tilining turli yozish uslublarini hisobga olish kerak.

Alohida test kategoriyalari:

| Test turi           | Namuna                     |
| ------------------- | -------------------------- |
| Latin Uzbek         | Juda yaxshi ekan           |
| Cyrillic Uzbek      | Жуда яхши экан             |
| Apostrophe variants | zo'r / zo‘r / zòr          |
| Informal Uzbek      | zor ekan gap yoq           |
| Russian mixed       | Kachestvo juda yomon       |
| Short text          | zo‘r                       |
| Negation            | yomon emas                 |
| Sarcasm             | zo‘r xizmat, 3 soat kutdik |
| Emoji               | Juda yaxshi 😍             |
| Typo                | yahshi, mazzali            |

Har bir kichik to‘plam bo‘yicha alohida metrikalar chiqariladi.

## **4.5. Confidence va abstention**

Foydalanuvchiga confidence ko‘rsatamiz. Lekin 99% confidence 99% kafolat degani emas.

Model kalibrlanadi va noaniq holatlarda quyidagi javobni qaytarishi mumkin:

`NEEDS_REVIEW`

Dastlab abstention siyosatini validation set asosida belgilaymiz. Masalan, confidence chegarasi 0.60 dan past bo‘lsa yoki top-2 ehtimolliklar orasidagi farq juda kichik bo‘lsa, natija shubhali deb belgilanishi mumkin. Bu chegaralar tajriba bilan tasdiqlanadi.

## **4.6. Model experiment tracking**

Har bir trening quyidagi ma’lumotlarni saqlaydi:

- Experiment ID.
- Model architecture.
- Base model.
- Dataset version.
- Dataset checksum.
- Label mapping version.
- Hyperparameters.
- Train duration.
- Hardware.
- Metrics.
- Error examples.
- Artifact location.
- Git commit hash.

Model versiyasi, masalan:

`usi-tahrirchi-v001`

`usi-xlmroberta-v001`

Model kartasida uning ishlash sohasi, cheklovlari, test natijalari, training data va ma’lum xatolari yoziladi.

## **4.7. Final ML deliverables**

ML bosqichi yakunida quyidagilar bo‘lishi shart:

1. Tozalangan dataset.
2. Dataset card.
3. Reproducible training scripts.
4. Kamida uchta model natijasi.
5. Evaluation report.
6. Confusion matrix.
7. Per-class classification report.
8. Error analysis.
9. Final model artifact.
10. Model card.
11. Inference pipeline.

# **5. Backend Architecture**

## **5.1. Backend vazifalari**

Backend model va frontend o‘rtasidagi barcha amallarni boshqaradi.

Asosiy mas’uliyatlar:

- Authentication.
- Authorization.
- Matnni qabul qilish.
- Matn validation.
- NLP preprocessing.
- Model inference.
- Batch job management.
- Dataset boshqaruvi.
- Analytics aggregation.
- Report generation.
- Database operations.
- Audit logging.

## **5.2. Tanlanadigan texnologiya**

**FastAPI + Python**

Sabablari:

- Python ML ekotizimi bilan bir xil til.
- REST API ishlab chiqish qulay.
- Pydantic orqali request validation.
- OpenAPI documentation avtomatik.
- PyTorch va Transformers bilan integratsiya.

## **5.3. Backend modullari**

| Module        | Mas’uliyati                 |
| ------------- | --------------------------- |
| auth          | Login va register           |
| users         | Profil va rollar            |
| workspaces    | Workspace management        |
| projects      | Analysis project management |
| datasets      | Dataset upload va metadata  |
| preprocessing | Matnni tayyorlash           |
| inference     | Model prediction            |
| batch         | Asinxron tahlil             |
| analytics     | Statistik agregatsiya       |
| reports       | CSV/XLSX/PDF export         |
| models        | Model registry              |
| feedback      | Inson tuzatishlari          |
| audit         | Muhim harakatlar logi       |

## **5.4. Single text prediction flow**

\<box border radius="lg" padding={3} gap={2}>\
&#x20; \<box background="surface-secondary" radius="md" padding={3} align=center>\
&#x20;   \*\*React Frontend\*\*\
&#x20;   \<text color="secondary" size="xs">Text submission\</text>\
&#x20; \</box>\
&#x20; \<box align=center>\<icon name="arrow-down" color="secondary"/>\</box>\
&#x20; \<box background="surface-secondary" radius="md" padding={3} align=center>\
&#x20;   \*\*FastAPI\*\*\
&#x20;   \<text color="secondary" size="xs">Validation, authentication\</text>\
&#x20; \</box>\
&#x20; \<box align=center>\<icon name="arrow-down" color="secondary"/>\</box>\
&#x20; \<box background="surface-secondary" radius="md" padding={3} align=center>\
&#x20;   \*\*NLP Pipeline\*\*\
&#x20;   \<text color="secondary" size="xs">Language, script, normalization\</text>\
&#x20; \</box>\
&#x20; \<box align=center>\<icon name="arrow-down" color="secondary"/>\</box>\
&#x20; \<box background="rgba(59,130,246,0.09)" radius="md" padding={3} align=center>\
&#x20;   \*\*Inference Engine\*\*\
&#x20;   \<text color="secondary" size="xs">TahrirchiBERT / model version\</text>\
&#x20; \</box>\
&#x20; \<box align=center>\<icon name="arrow-down" color="secondary"/>\</box>\
&#x20; \<box background="surface-secondary" radius="md" padding={3} align=center>\
&#x20;   \*\*Prediction Formatter\*\*\
&#x20;   \<text color="secondary" size="xs">Labels, probabilities, review status\</text>\
&#x20; \</box>\
&#x20; \<box align=center>\<icon name="arrow-down" color="secondary"/>\</box>\
&#x20; \<box background="surface-secondary" radius="md" padding={3} align=center>\
&#x20;   \*\*PostgreSQL\*\*\
&#x20;   \<text color="secondary" size="xs">Prediction history and metadata\</text>\
&#x20; \</box>\
\</box>\


## **5.5. Model loading**

Model har bir API request kelganda qayta yuklanmasligi kerak.

Inference service ishga tushganda:

1. Model registry'dan faol modelni topadi.
2. Model artifact va tokenizer yuklanadi.
3. Device aniqlanadi: CPU yoki CUDA.
4. Model evaluation mode'ga o‘tkaziladi.
5. Health check bajariladi.
6. Prediction qabul qilish boshlanadi.

Model yuklanmagan bo‘lsa, servis o‘zini healthy deb ko‘rsatmaydi.

## **5.6. API endpoints**

| Method | Endpoint                         | Vazifasi              |
| ------ | -------------------------------- | --------------------- |
| POST   | `/api/v1/auth/register`          | Ro‘yxatdan o‘tish     |
| POST   | `/api/v1/auth/login`             | Login                 |
| POST   | `/api/v1/auth/logout`            | Logout                |
| GET    | `/api/v1/me`                     | Profil                |
| GET    | `/api/v1/dashboard/overview`     | Dashboard             |
| POST   | `/api/v1/predictions`            | Bitta matn tahlili    |
| GET    | `/api/v1/predictions/DIL0`     | Prediction tafsiloti  |
| POST   | `/api/v1/batches`                | Batch upload          |
| GET    | `/api/v1/batches/DIL1`         | Batch status          |
| GET    | `/api/v1/batches/DIL2/results` | Batch natijalari      |
| GET    | `/api/v1/datasets`               | Datasetlar            |
| POST   | `/api/v1/datasets`               | Dataset yaratish      |
| GET    | `/api/v1/analytics`              | Analytics             |
| POST   | `/api/v1/reports`                | Report yaratish       |
| GET    | `/api/v1/models`                 | Model versiyalari     |
| GET    | `/api/v1/models/metrics`         | Model metrikalari     |
| POST   | `/api/v1/feedback`               | Prediction correction |
| GET    | `/health`                        | Health check          |
| GET    | `/ready`                         | Readiness check       |

## **5.7. Prediction response schema**

Backend quyidagi shakldagi javobni qaytaradi:

```
{
  "prediction_id": "uuid",
  "input": {
    "original_text": "Mahsulot juda yaxshi ekan",
    "language": "uz",
    "script": "latin"
  },
  "result": {
    "label": "POSITIVE",
    "confidence": 0.94,
    "status": "PREDICTED",
    "probabilities": {
      "positive": 0.94,
      "negative": 0.03,
      "neutral": 0.03
    }
  },
  "model": {
    "name": "tahrirchi-bert",
    "version": "usi-tahrirchi-v001"
  },
  "processing_time_ms": 42
}
```

Bu JSON faqat API formatining misoli. `confidence` qiymati haqiqiy inference va kalibrlashdan olinadi.

## **5.8. Batch processing**

Batch jarayonlari API request davomida sinxron bajarilmaydi.

Ishlash tartibi:

1. Foydalanuvchi CSV yoki XLSX yuklaydi.
2. Backend fayl turi va hajmini tekshiradi.
3. Dataset metadata yaratiladi.
4. Batch job queue'ga yuboriladi.
5. Worker ma’lumotlarni kichik batchlarga ajratadi.
6. Model prediction bajaradi.
7. Natijalar database yoki faylga yoziladi.
8. Job completed/failed holatiga o‘tadi.
9. Frontend progress va natijalarni ko‘rsatadi.

Boshlang‘ich chegaralar: 10 MB gacha fayl, 50,000 qatorgacha yozuv. Bu server resurslari bilan test qilinib, kerak bo‘lsa o‘zgartiriladi.

# **6. Database Design**

## **6.1. PostgreSQL**

Asosiy database sifatida PostgreSQL tanlanadi.

Sabablari:

- Relational data.
- Foreign key constraints.
- Indexing.
- Aggregation queries.
- Transaction support.
- JSONB metadata.

## **6.2. Database entity'lari**

| Table             | Vazifasi                        |
| ----------------- | ------------------------------- |
| users             | Foydalanuvchilar                |
| workspaces        | Workspace                       |
| workspace_members | Rollar                          |
| projects          | Analysis projects               |
| datasets          | Dataset metadata                |
| dataset_versions  | Dataset versions                |
| dataset_records   | Foydalanuvchi yuklagan yozuvlar |
| model_versions    | Model registry                  |
| training_runs     | Trening tajribalari             |
| evaluations       | Model evaluation                |
| prediction_runs   | Tahlil sessiyalari              |
| predictions       | Bashorat natijalari             |
| batch_jobs        | Batch ishlari                   |
| feedback          | Inson tuzatishlari              |
| reports           | Generated reports               |
| audit_events      | Audit trail                     |

## **6.3. Asosiy bog‘lanishlar**

- Bitta user bir nechta workspace'ga a’zo bo‘lishi mumkin.
- Workspace bir nechta project'ga ega bo‘ladi.
- Project bir nechta dataset ishlatishi mumkin.
- Dataset bir nechta versiyaga ega bo‘ladi.
- Model version ko‘plab prediction'larda ishlatiladi.
- Batch job ko‘plab prediction natijalarini yaratadi.
- Feedback alohida prediction bilan bog‘lanadi.

## **6.4. Ma’lumotlarni saqlash qoidalari**

Matnlar katta miqdorda bo‘lishi mumkinligi sababli:

- Database'da metadata va zarur prediction natijalari saqlanadi.
- Katta dataset fayllari object storage'da saqlanadi.
- Fayl uchun checksum yuritiladi.
- Har bir batch job model version bilan bog‘lanadi.
- O‘chirib tashlangan ma’lumotlar belgilangan retention siyosati bo‘yicha tozalanadi.

Raw datasetlar, platformaga yuklangan shaxsiy materiallar va model trening korpusi bitta tushuncha sifatida qaralmaydi.

# **7. Frontend va UI/UX Design**

Bu bo‘lim mahsulotning tashqi ko‘rinishini belgilaydi. Dizayn portfolio darajasida bo‘lishi kerak. Oddiy admin panelga o‘xshab qolmasligi lozim.

## **7.1. Dizayn konsepsiyasi**

\<box border radius="2xl" padding={3} gap={2}>\
&#x20; \<AsyncImage query="High fidelity dark SaaS analytics dashboard interface premium navy indigo minimal cards charts sidebar modern typography" aspectRatio="16:9" width="100%"/>\
&#x20; \*\*Design direction: Professional AI Analytics\*\*\


\<text color="secondary" size="sm">Minimalistik, yuqori sifatli SaaS interfeysi. Chalg‘ituvchi dekoratsiya yo‘q, asosiy e’tibor ma’lumot, grafiklar va tahlil natijalarida.\</text>\
\<row wrap="wrap" gap={2}>\
\<badge>Clean layout\</badge>\
\<badge>Modern charts\</badge>\
\<badge>Responsive\</badge>\
\<badge>Dark & Light\</badge>\
\</row>\
\</box>

Tavsiya etilgan dizayn xususiyatlari:

- Asosiy ranglar: navy, slate va indigo.
- Accent rang: binafsha yoki ko‘kimtir-indigo.
- Positive: yashil.
- Negative: qizil.
- Neutral: slate yoki yumshoq amber.
- Fon: oq va juda och kulrang, dark mode'da chuqur navy.
- Kartalar: yengil border, ixcham radius.
- Grafiklar: minimal grid, tushunarli legend.
- Animatsiyalar: qisqa va faqat foydali holatlarda.

## **7.2. Design tokens**

| Token          | Qiymat    |
| -------------- | --------- |
| Primary        | `#635BDB` |
| Primary hover  | `#5149C6` |
| App background | `#F7F8FC` |
| Surface        | `#FFFFFF` |
| Text primary   | `#182230` |
| Text secondary | `#667085` |
| Border         | `#E5E7EF` |
| Positive       | `#159B72` |
| Negative       | `#DC5A62` |
| Neutral        | `#8792A5` |

Dark mode alohida semantik tokenlarga ega bo‘ladi. Oddiy rangni shunchaki teskari qilish yetarli emas.

**Typography:**

- Asosiy shrift: Inter yoki Geist.
- O‘zbek lotin va kirill belgilarini qo‘llaydigan fallback: Noto Sans.
- Page title: 24–30 px.
- Section title: 18–20 px.
- Body: 14–16 px.
- Caption: 12–13 px.

## **7.3. Umumiy dashboard layout**

\<box border radius="2xl" padding={2} gap={2}>\
&#x20; \<box background="#171D35" theme="dark" radius="lg" padding={3} gap={3}>\
&#x20;   \<row align=center justify="between">\
&#x20;     \<row align=center gap={2}>\
&#x20;       \<box background="#635BDB" radius="md" size="30px" align=center justify=center>\
&#x20;         \<icon name="brain-circuit" color="#FFFFFF"/>\
&#x20;       \</box>\
&#x20;       \*\*USI\*\*\
&#x20;     \</row>\
&#x20;     \<icon name="bell" color="#D6D9E7"/>\
&#x20;   \</row>\
&#x20;   \<divider color="#414861"/>\
&#x20;   \<text color="#AAAFC3" size="xs" weight="semibold">WORKSPACE\</text>\
&#x20;   {#each [{i:"layout-dashboard",t:"Overview",active:true},{i:"scan-text",t:"Analyzer"},{i:"files",t:"Batch Analysis"},{i:"database",t:"Datasets"},{i:"chart-no-axes-combined",t:"Analytics"},{i:"file-chart-column",t:"Reports"},{i:"cpu",t:"Model Lab"}] as x}\
&#x20;     \<row background={x.active?"#343C60":"transparent"} radius="md" padding={2} align=center gap={2}>\
&#x20;       \<icon name={x.i} color={x.active?"#FFFFFF":"#ADB4CB"}/>\
&#x20;       \<text color={x.active?"#FFFFFF":"#ADB4CB"} size="sm" weight={x.active?"semibold":"normal"}>{x.t}\</text>\
&#x20;     \</row>\
&#x20;   {/each}\
&#x20;   \<spacer/>\
&#x20;   \<divider color="#414861"/>\
&#x20;   \<row align=center gap={2}>\
&#x20;     \<icon name="settings" color="#ADB4CB"/>\
&#x20;     \<text color="#ADB4CB" size="sm">Settings\</text>\
&#x20;   \</row>\
&#x20; \</box>\
&#x20; \<box padding={2} gap={2}>\
&#x20;   \<row justify="between" align=center>\
&#x20;     \*\*Overview\*\*\
&#x20;     \<badge color="success">Demo data\</badge>\
&#x20;   \</row>\
&#x20;   \<text color="secondary" size="xs">Your sentiment intelligence workspace\</text>\
&#x20;   \<grid columns={2} gap={2}>\
&#x20;     {#each [{t:"Analyzed texts",n:"12,480"},{t:"Positive",n:"68.4%"},{t:"Negative",n:"19.2%"},{t:"Neutral",n:"12.4%"}] as x}\
&#x20;       \<grid-item>\
&#x20;         \<box border radius="md" padding={2} gap={1}>\
&#x20;           \<text size="xs" color="secondary">{x.t}\</text>\
&#x20;           \<title size="xl" tabularNums>{x.n}\</title>\
&#x20;         \</box>\
&#x20;       \</grid-item>\
&#x20;     {/each}\
&#x20;   \</grid>\
&#x20;   \<box border radius="md" padding={2} gap={2}>\
&#x20;     \*\*Sentiment over time\*\*\
&#x20;     \<Chart content={{"chartType":"line","xKey":"day","series":[{"dataKey":"positive","label":"Positive"},{"dataKey":"negative","label":"Negative"},{"dataKey":"neutral","label":"Neutral"}],"data":[{"day":"Mon","positive":60,"negative":18,"neutral":22},{"day":"Tue","positive":64,"negative":20,"neutral":16},{"day":"Wed","positive":59,"negative":24,"neutral":17},{"day":"Thu","positive":68,"negative":17,"neutral":15},{"day":"Fri","positive":71,"negative":16,"neutral":13},{"day":"Sat","positive":67,"negative":20,"neutral":13},{"day":"Sun","positive":73,"negative":15,"neutral":12}]}}/>\
&#x20;   \</box>\
&#x20;   \<caption color="secondary">Bu maket faqat interfeys konsepsiyasini ko‘rsatadi.\</caption>\
&#x20; \</box>\
\</box>\


### **Layout o‘lchamlari**

| Element                | Tavsiya            |
| ---------------------- | ------------------ |
| Sidebar                | 248 px             |
| Header                 | 68 px              |
| Main content max width | 1440 px            |
| Page padding           | 28–32 px           |
| Card radius            | 12–16 px           |
| Standard spacing       | 8 px grid          |
| Mobile sidebar         | Collapsible drawer |

Desktop birinchi darajali dizayn bo‘ladi. Tablet va mobile uchun alohida moslashuvlar ishlanadi.

## **7.4. Page 01: Landing Page**

\<AsyncImage query="Modern AI SaaS startup landing page white minimal navy purple gradient hero large headline product analytics dashboard preview professional website design" aspectRatio="16:9" width="100%"/>

Landing page mahsulotni tanishtiradi.

Bo‘limlari:

1. Navbar.
2. Hero section.
3. Product preview.
4. Features.
5. How it works.
6. Example analysis.
7. Supported language.
8. Technology / research credibility.
9. CTA.
10. Footer.

Hero matni:

**Understand What People Think. In Uzbek.**

"O‘zbek tilidagi mijoz fikrlarini AI yordamida tahlil qiling. Sentimentni aniqlang, tendensiyalarni kuzating va ma’lumotlarga asoslangan qarorlar qabul qiling."

CTA:

- Try Analyzer.
- Explore Demo.

## **7.5. Page 02: Authentication**

\<AsyncImage query="Modern minimal SaaS login authentication page split screen branding abstract gradient illustration professional UI" aspectRatio="16:9" width="100%"/>

Login va register sahifalari:

- Email.
- Password.
- Confirm password.
- Password visibility.
- Remember me.
- Forgot password.
- Validation.
- Error states.
- Success states.

MVP'da Google OAuth majburiy emas. Oddiy email va password autentifikatsiyasi yetarli.

## **7.6. Page 03: Overview Dashboard**

\<AsyncImage query="Modern SaaS analytics sentiment dashboard with sidebar KPI cards sentiment pie chart trend graph recent analysis table indigo clean interface" aspectRatio="16:9" width="100%"/>

Asosiy statistikalar:

- Total analyzed.
- Positive ratio.
- Negative ratio.
- Neutral ratio.
- Average confidence.
- Analysis trend.
- Top sources.
- Domain breakdown.

Grafiklar:

1. Sentiment distribution.
2. Sentiment over time.
3. Sentiment by domain.
4. Recent predictions.
5. Low-confidence predictions.

Filterlar:

- Last 7 days.
- Last 30 days.
- Last 90 days.
- Custom period.
- Dataset.
- Domain.
- Model version.

Dashboard faqat hisoblash vaqti, statusi va kerakli filtrlari asosida haqiqiy prediction ma’lumotlarini ko‘rsatadi. Demo dataset bo‘lsa, u alohida belgi bilan ko‘rsatiladi.

## **7.7. Page 04: Single Text Analyzer**

\<AsyncImage query="Clean premium sentiment analysis application interface large text input panel analyze button result sentiment score confidence card probability visualization" aspectRatio="16:9" width="100%"/>

Bu mahsulotning eng muhim sahifalaridan biri.

Chap panel:

- Text area.
- Character counter.
- Paste text.
- Clear button.
- Language indicator.
- Analyze button.

O‘ng panel:

- Predicted sentiment.
- Confidence.
- Probability distribution.
- Model version.
- Processing time.
- Prediction history.
- Feedback button.

Matn chegarasi: dastlab 5,000 belgi.

Quyidagi holatlar aniq ko‘rsatilishi kerak:

- Empty input.
- Invalid text.
- Text too long.
- Unsupported language.
- Model unavailable.
- Low-confidence result.
- Successful prediction.

## **7.8. Page 05: Batch Analysis**

\<AsyncImage query="Professional SaaS CSV Excel upload drag drop batch processing analytics interface file validation progress results table modern UI" aspectRatio="16:9" width="100%"/>

Upload paneli:

- Drag and drop.
- CSV.
- XLSX.
- File size.
- Row count.
- Column selection.

Foydalanuvchi qaysi ustunda matn borligini tanlaydi.

Masalan:

Batch processing status:

`UPLOADED → VALIDATING → QUEUED → PROCESSING → COMPLETED`

Xato holatlar:

`FAILED`, `CANCELLED`, `PARTIALLY_COMPLETED`.

Natijalar jadvali:

| Original text         | Sentiment | Confidence |
| --------------------- | --------- | ---------- |
| Juda yaxshi mahsulot  | Positive  | 96%        |
| Menga yoqmadi         | Negative  | 91%        |
| Bugun buyurtma berdim | Neutral   | 85%        |

Natijani CSV yoki XLSX shaklida yuklab olish mumkin.

## **7.9. Page 06: Datasets**

\<AsyncImage query="Data management SaaS table dataset registry interface upload dataset preview schema row counts validation status professional light dashboard" aspectRatio="16:9" width="100%"/>

Dataset sahifasida:

- Dataset name.
- Source.
- Version.
- Rows.
- Columns.
- Class distribution.
- Language.
- Domain.
- License.
- Created date.
- Validation status.

Dataset preview:

- Birinchi 20–50 qator.
- Search.
- Filters.
- Label distribution chart.
- Duplicate count.
- Missing value count.

Datasetni o‘chirish, yangi versiya yaratish va manba ma’lumotlarini ko‘rish imkoniyati bo‘ladi.

## **7.10. Page 07: Analytics**

\<AsyncImage query="Business intelligence SaaS advanced analytics dashboard sentiment analysis multi chart graphs date filters domain comparison professional interface" aspectRatio="16:9" width="100%"/>

Bu sahifada:

- Sentiment trends.
- Weekly/monthly comparisons.
- Domain-level sentiment.
- Product/category comparison.
- Confidence distribution.
- Frequently occurring keywords.
- Negative feedback trends.

Keyword analysis dastlab oddiy statistik usul bilan bajariladi. So‘zlar avtomatik ravishda "muammo" yoki "sabab" deb talqin qilinmaydi.

Kelajakda aspect-based sentiment analysis qo‘shish mumkin. Masalan, bitta sharh ichida mahsulot sifati ijobiy, yetkazib berish salbiy ekanini alohida aniqlash.

## **7.11. Page 08: Reports**

\<AsyncImage query="Modern SaaS report builder analytics export PDF download dashboard clean interface" aspectRatio="16:9" width="100%"/>

Hisobot tarkibi:

- Report title.
- Selected date range.
- Dataset.
- Number of analyzed comments.
- Sentiment distribution.
- Chart.
- Major findings.
- Confidence summary.
- Model version.
- Generated date.

Eksport:

- CSV.
- XLSX.
- PDF.

Hisobotda AI tomonidan avtomatik yaratilgan xulosa bo‘lsa, u modelning aniq prediction'i emas, qo‘shimcha tahliliy matn ekanligi ko‘rsatiladi.

## **7.12. Page 09: Model Lab**

\<AsyncImage query="Machine learning experiment tracking model comparison dashboard table macro F1 accuracy charts model versions clean research UI" aspectRatio="16:9" width="100%"/>

Bu sahifa sizning ML bilimlaringizni ko‘rsatadigan muhim qism.

Unda:

- Model registry.
- Model versions.
- Dataset versions.
- Experiment history.
- Training parameters.
- Evaluation metrics.
- Confusion matrices.
- Model comparison.
- Deployment status.

Model comparison jadvali:

| Model         | Accuracy | Macro F1 | Latency  |
| ------------- | -------- | -------- | -------- |
| TF-IDF LR     | Measured | Measured | Measured |
| Linear SVM    | Measured | Measured | Measured |
| TahrirchiBERT | Measured | Measured | Measured |
| XLM-R         | Measured | Measured | Measured |

Bu yerda oldindan raqamlar yozib qo‘yilmaydi. Faqat haqiqiy experiment natijalari ko‘rsatiladi.

## **7.13. Page 10: Settings**

- User profile.
- Workspace name.
- Workspace members.
- Role management.
- Theme.
- Language.
- Default model.
- Data retention.
- API keys, keyingi bosqichda.
- Account deletion.

# **8. Frontend Technical Architecture**

## **8.1. Frontend texnologiyalari**

**React / Next.js + TypeScript**

| Texnologiya     | Vazifasi                |
| --------------- | ----------------------- |
| Next.js         | Application framework   |
| TypeScript      | Type safety             |
| Tailwind CSS    | Styling                 |
| shadcn/ui       | UI component foundation |
| Recharts        | Analytics charts        |
| TanStack Query  | API data fetching       |
| React Hook Form | Form handling           |
| Zod             | Input validation        |
| Lucide Icons    | Icons                   |

Barcha sahifalarda bitta design system ishlatiladi. Har bir sahifani o‘zicha yaratib, rang va o‘lchamlar bir-biridan farq qilib ketishiga yo‘l qo‘ymaymiz.

## **8.2. Reusable components**

Quyidagi komponentlar bir marta ishlab chiqilib, ko‘plab sahifalarda ishlatiladi:

**Layout**

- AppSidebar.
- AppHeader.
- PageContainer.
- PageHeader.
- WorkspaceSwitcher.
- UserMenu.

**Data**

- DataTable.
- StatCard.
- ChartCard.
- DateRangeFilter.
- SearchInput.
- FilterDropdown.
- Pagination.

**ML**

- SentimentBadge.
- ConfidenceBar.
- ProbabilityDistribution.
- ModelVersionBadge.
- PredictionResult.
- LowConfidenceWarning.

**Forms**

- TextInput.
- TextArea.
- FileUploader.
- SelectField.
- FormError.
- LoadingButton.

**Feedback**

- Toast.
- ConfirmationDialog.
- EmptyState.
- ErrorState.
- LoadingSkeleton.

## **8.3. UI holatlari**

Har bir asosiy komponent to‘rtta holatni qo‘llashi kerak:

1. Default.
2. Loading.
3. Empty.
4. Error.

Masalan, Dashboard hali ma’lumotga ega bo‘lmasa, bo‘sh grafik ko‘rsatish o‘rniga foydalanuvchiga birinchi tahlilni boshlash taklif qilinadi.

## **8.4. Responsive design**

| Ekran           | Talab                |
| --------------- | -------------------- |
| Desktop 1440 px | To‘liq dashboard     |
| Laptop 1280 px  | Moslashuvchi grid    |
| Tablet 768 px   | Collapsible sidebar  |
| Mobile 375 px   | Bitta ustunli layout |

Mobile'da katta grafiklar ekran tashqarisiga chiqmasligi, jadvallar esa horizontal scroll yoki mobil-card ko‘rinishida ishlashi kerak.

## **8.5. Accessibility**

- Klaviatura bilan navigatsiya.
- Focus indicator.
- Tugmalarga tushunarli nom.
- Rasmlarga alt text.
- Yetarli rang kontrasti.
- Sentiment faqat rang bilan bildirilmasligi.
- Screen reader uchun semantik HTML.
- Chart uchun jadval ko‘rinishida alternativ ma’lumot.

# **9. Tizimning umumiy texnik arxitekturasi**

## **9.1. Arxitektura qarori**

Dastlab **Modular Monolith** arxitekturasidan foydalanamiz.

Bu bir-biridan ajratilgan modullarni bitta boshqariladigan application ichida saqlashni anglatadi.

Mikroservislar, Kafka, Spark va Kubernetes MVP uchun shart emas. Ularni faqat tizimning real yuklamasi va talablar sabab bo‘lgandagina qo‘shamiz.

## **9.2. High-level architecture**

\<CodeBlock language="mermaid" editable>\
flowchart TB\
&#x20;   U["User"] --> FE["Next.js Frontend"]\
&#x20;   FE --> API["FastAPI Backend"]\
&#x20;   API --> AUTH["Authentication / RBAC"]\
&#x20;   API --> NLP["NLP Preprocessing"]\
&#x20;   NLP --> INF["ML Inference Engine"]\
&#x20;   INF --> MODEL["Versioned Transformer Model"]\
&#x20;   API --> DB[("PostgreSQL")]\
&#x20;   API --> REDIS[("Redis Queue")]\
&#x20;   REDIS --> WORKER["Batch Worker"]\
&#x20;   WORKER --> INF\
&#x20;   WORKER --> STORAGE["Object Storage"]\
&#x20;   API --> STORAGE\
&#x20;   INF --> DB\
&#x20;   API --> ANALYTICS["Analytics / Reports"]\
\</CodeBlock>\


## **9.3. Tizimning tarkibi**

**Frontend:** foydalanuvchi bilan ishlash.

**Backend:** biznes mantig‘i va API.

**ML inference:** matnni tasniflash.

**Batch worker:** katta fayllarni asinxron qayta ishlash.

**PostgreSQL:** asosiy metadata va natijalar.

**Redis:** job queue va kerakli vaqtinchalik ma’lumotlar.

**Object storage:** katta fayllar va exportlar.

MVP'da lokal development uchun MinIO kabi S3-compatible storage yoki boshqariladigan fayl saqlashdan foydalanish mumkin.

## **9.4. Deployment arxitekturasi**

Boshlanishida Docker Compose yetarli:

- frontend.
- backend.
- worker.
- postgres.
- redis.
- storage, zaruratga qarab.

ML trening esa alohida research muhitida, masalan Kaggle yoki Google Colab GPU'da bajarilishi mumkin. Trening natijasi model artifact sifatida application muhitiga ko‘chiriladi.

Shu orqali GPU bo‘lmagan serverda ham CPU inference imkoniyatini tekshirish mumkin.

# **10. Repository va loyiha papkalari**

Bu loyiha tartibli kod strukturasi bilan boshlanishi kerak.

Tavsiya etilgan asosiy repository:

`uzbek-sentiment-intelligence`

```
uzbek-sentiment-intelligence/
│
├── frontend/
│   ├── app/
│   │   ├── (auth)/
│   │   │   ├── login/
│   │   │   └── register/
│   │   │
│   │   ├── (dashboard)/
│   │   │   ├── overview/
│   │   │   ├── analyzer/
│   │   │   ├── batch/
│   │   │   ├── datasets/
│   │   │   ├── analytics/
│   │   │   ├── reports/
│   │   │   ├── model-lab/
│   │   │   └── settings/
│   │   │
│   │   ├── layout.tsx
│   │   └── page.tsx
│   │
│   ├── components/
│   │   ├── layout/
│   │   ├── charts/
│   │   ├── analyzer/
│   │   ├── datasets/
│   │   ├── batch/
│   │   └── ui/
│   │
│   ├── hooks/
│   ├── lib/
│   ├── services/
│   ├── types/
│   ├── styles/
│   └── tests/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── v1/
│   │   │
│   │   ├── core/
│   │   ├── auth/
│   │   ├── users/
│   │   ├── workspaces/
│   │   ├── projects/
│   │   ├── datasets/
│   │   ├── preprocessing/
│   │   ├── inference/
│   │   ├── batch/
│   │   ├── analytics/
│   │   ├── reports/
│   │   ├── models/
│   │   ├── feedback/
│   │   ├── database/
│   │   └── main.py
│   │
│   ├── migrations/
│   ├── tests/
│   └── requirements.txt
│
├── ml/
│   ├── configs/
│   ├── data/
│   │   ├── raw/
│   │   ├── interim/
│   │   ├── processed/
│   │   └── gold/
│   │
│   ├── notebooks/
│   ├── src/
│   │   ├── ingestion/
│   │   ├── cleaning/
│   │   ├── labeling/
│   │   ├── tokenization/
│   │   ├── features/
│   │   ├── training/
│   │   ├── evaluation/
│   │   └── inference/
│   │
│   ├── experiments/
│   ├── artifacts/
│   ├── reports/
│   └── tests/
│
├── infrastructure/
│   ├── docker/
│   ├── nginx/
│   └── scripts/
│
├── docs/
│   ├── PROJECT_SPEC.md
│   ├── ARCHITECTURE.md
│   ├── DATA_DICTIONARY.md
│   ├── DATA_CARD.md
│   ├── MODEL_CARD.md
│   ├── API_DOCUMENTATION.md
│   ├── DESIGN_SYSTEM.md
│   ├── PRIVACY.md
│   └── EXPERIMENT_REPORTS/
│
├── scripts/
├── docker-compose.yml
├── .env.example
├── .gitignore
├── README.md
└── LICENSE
```

### **Papka bo‘yicha muhim qoidalar**

`raw/` hech qachon tozalangan dataset bilan almashtirilmaydi.

`artifacts/` ichida model fayllari, katta datasetlar va maxfiy ma’lumotlar Git'ga nazoratsiz yuborilmaydi. Ular storage yoki release artifact sifatida boshqariladi.

`notebooks/` faqat tadqiqot va tajriba uchun. Takroran bajarilishi kerak bo‘lgan pipeline funksiyalari `src/` ichida bo‘ladi.

`docs/` loyiha bilan birga yangilanadi. Kod o‘zgarsa, mos dokumentatsiya ham yangilanadi.

# **11. Security, Privacy va Data Governance**

ML mahsulotda foydalanuvchi yuklagan matnlar ham ma’lumot hisoblanadi. Ularni istalgan joyda saqlash yoki uchinchi tomon xizmatiga uzatish mumkin emas.

## **11.1. Authentication security**

- Password hashing: Argon2id.
- HTTPS.
- Secure session yoki qisqa muddatli token.
- HttpOnly va Secure cookie'lar, cookie-based session ishlatilsa CSRF himoyasi bilan.
- Login rate limiting.
- Password reset token expiry.
- Role-based authorization.
- Workspace isolation.

## **11.2. File security**

- Faqat CSV va XLSX.
- Fayl hajmi chegaralangan.
- MIME type va haqiqiy format tekshiriladi.
- Fayl nomi server tomonidan xavfsiz yaratiladi.
- Excel formula injection eksportda neytrallashtiriladi.
- Fayl kontenti bajariladigan kod sifatida ishlatilmaydi.
- Upload qilingan fayllar virus tekshiruvidan o‘tkazilishi imkoniyati ko‘rib chiqiladi.

## **11.3. Privacy**

- Foydalanuvchi ma’lumotlari workspace'lar orasida aralashmaydi.
- Keraksiz shaxsiy ma’lumotlar yig‘ilmaydi.
- PII aniqlansa, redaction mexanizmi qo‘llanadi.
- Matnlar uchinchi tomon AI xizmatlariga ruxsatsiz yuborilmaydi.
- Foydalanuvchi ma’lumotlari modelni qayta o‘qitish uchun avtomatik ishlatilmaydi.
- Retention va deletion qoidalari belgilanadi.
- Audit log yuritiladi.

## **11.4. Data governance**

Har bir dataset uchun:

- Source URL.
- Collection date.
- License.
- Usage rights.
- Original author.
- Processing history.
- Labeling methodology.
- Version.
- Checksum.

saqlanadi.

**Muhim cheklov:** Hugging Face'da dataset borligi uning istalgan tarzda qayta tarqatilishi yoki istalgan tijoriy maqsadda foydalanishiga avtomatik ruxsat bermaydi. Datasetning o‘z litsenziyasi va source platforma shartlari tekshiriladi.

# **12. Testing Strategy**

Tizimning barcha qismlari alohida va birgalikda sinovdan o‘tkaziladi.

## **12.1. ML testing**

- Dataset schema test.
- Label mapping test.
- Duplicate detection test.
- Train/test leakage test.
- Preprocessing test.
- Tokenizer test.
- Model shape test.
- Prediction schema test.
- Classification report test.
- Model loading test.
- CPU inference test.
- Confidence calibration test.
- Robustness test.

## **12.2. Backend testing**

- Unit tests.
- API integration tests.
- Authentication tests.
- Permission tests.
- Workspace isolation tests.
- Dataset upload tests.
- Batch job tests.
- Worker retry tests.
- Export tests.
- Database migrations tests.

## **12.3. Frontend testing**

- Component tests.
- Form validation.
- API error handling.
- Loading state.
- Empty state.
- Chart rendering.
- Responsive layout.
- Accessibility.
- Browser end-to-end tests.

## **12.4. Performance testing**

Quyidagilar o‘lchanadi:

- Single text p50 / p95 latency.
- Batch processing throughput.
- Memory consumption.
- CPU inference speed.
- GPU inference speed.
- Concurrent API requests.
- Database query performance.

Boshlang‘ich mahsulot uchun quyidagi ishchi maqsadlarni qo‘yish mumkin:

| Ko‘rsatkich             | Dastlabki target   |
| ----------------------- | ------------------ |
| API non-ML response p95 | 500 ms dan past    |
| Single inference p95    | 2 soniyadan past   |
| Health check            | 200 ms dan past    |
| Backend unit/API tests  | 90%+ core coverage |
| Critical ML regression  | 100%               |

Bular kafolatlangan natijalar emas. Server va model tanlangandan keyin o‘lchanadi. Test coverage yuqori bo‘lishi ham avtomatik ravishda dastur xatosiz degani emas.

# **13. Deployment va DevOps**

## **13.1. Development muhiti**

- Git.
- Python environment.
- Node.js environment.
- Docker.
- PostgreSQL.
- Redis.
- `.env.example`.

Har bir developer lokal kompyuterda projectni qayta ishga tushira olishi lozim.

## **13.2. CI/CD**

GitHub Actions orqali:

1. Backend lint.
2. Backend tests.
3. Frontend lint.
4. TypeScript check.
5. Frontend tests.
6. Build.
7. Docker image build.
8. Deployment.

Main branch'ga testlar muvaffaqiyatli o‘tmasdan deploy qilinmaydi.

## **13.3. Environments**

| Environment     | Maqsad                      |
| --------------- | --------------------------- |
| Local           | Development                 |
| Test            | Integration testing         |
| Staging         | Productionga o‘xshash sinov |
| Production demo | Portfolio demo              |

Secret'lar GitHub repository ichiga yozilmaydi.

## **13.4. Monitoring**

- Application logs.
- API errors.
- Inference duration.
- Batch failures.
- Worker health.
- Database health.
- Model loading status.

Model prediction statistikasi monitoring qilinadi, lekin raw personal matnlar umumiy loglarga yozilmaydi.

## **13.5. Production readiness**

Deploy qilingan platforma mavjudligi model professional tarzda tekshirilganini anglatmaydi. Model, dataset va software uchun alohida status yuritiladi.

# **14. Project Scope va Bosqichlar**

Hamma funksiyani bir kunda yaratishga urinish kerak emas. Biz mahsulotni bosqichlarga bo‘lamiz. Har bir bosqichda aniq natija va qabul qilish mezoni bo‘ladi.

## **14.1. Feature priority**

| Funksiya                  | Prioritet | Versiya |
| ------------------------- | --------- | ------- |
| Authentication            | Must      | MVP     |
| Overview                  | Must      | MVP     |
| Single Analyzer           | Must      | MVP     |
| 3-class classifier        | Must      | MVP     |
| Batch CSV/XLSX            | Must      | MVP     |
| Prediction history        | Must      | MVP     |
| Dataset management        | Must      | MVP     |
| Analytics charts          | Must      | MVP     |
| Model evaluation          | Must      | MVP     |
| PDF reports               | Should    | V1      |
| Workspace collaboration   | Should    | V1      |
| Feedback correction       | Should    | V1      |
| Public inference API keys | Could     | V2      |
| Real-time streaming       | Could     | V2      |
| Aspect-based sentiment    | Could     | V2      |
| Emotion classification    | Could     | V2      |
| Sarcasm detection         | Could     | V2      |

## **14.2. Phase 0: Project Foundation**

**Maqsad:** loyiha dizayni, talablar, texnik qarorlar va repository tayyorlash.

Ishlar:

- Project repository yaratish.
- README tayyorlash.
- Architecture diagram.
- Technology selection.
- Requirements documentation.
- UI wireframes.
- Design system.
- Open-source inventory.
- License audit.
- Git workflow.

\<badge color="success">Acceptance criteria\</badge>

- Barcha modullar hujjatlashtirilgan.
- Arxitektura kelishilgan.
- Repository strukturasi tayyor.
- Tashqi manbalar va litsenziyalar qayd etilgan.
- MVP va keyingi versiyalar chegarasi aniq.

## **14.3. Phase 1: Data Collection va Data Engineering**

**Maqsad:** yuqori sifatli, hujjatlashtirilgan o‘zbekcha sentiment dataset yaratish.

Ishlar:

1. UzEDSA yuklab olish.
2. Uzum datasetini olish.
3. Oldingi NLP notebookdagi kodni audit qilish.
4. Data source registry.
5. Raw data storage.
6. Cleaning pipeline.
7. Label mapping.
8. Duplicate removal.
9. Text normalization.
10. Source-aware splitting.
11. Gold dataset.
12. Dataset reports.

\<badge color="success">Acceptance criteria\</badge>

- Dataset schema valid.
- Raw va processed fayllar alohida.
- Barcha yozuvlarda source traceability mavjud.
- Class distribution hisoblangan.
- Mixed alohida boshqariladi.
- Near-duplicate va leakage tekshiruvlari bajarilgan.
- Gold test set hujjatlashtirilgan.
- Dataset version va checksum yaratilgan.

## **14.4. Phase 2: ML Research**

**Maqsad:** eng yaxshi modelni eksperiment orqali tanlash.

Ishlar:

- TF-IDF Logistic Regression.
- TF-IDF SVM.
- TahrirchiBERT fine-tuning.
- XLM-R fine-tuning.
- mBERT benchmark.
- Hyperparameter tuning.
- Error analysis.
- Confidence calibration.
- Robustness evaluation.
- Model comparison.

\<badge color="success">Acceptance criteria\</badge>

- Kamida 4 ta to‘liq benchmark.
- Bir xil test protokoli.
- Macro F1 va per-class report.
- Confusion matrix.
- Gold set evaluation.
- Model card.
- Final model tanlash bo‘yicha asoslangan qaror.

## **14.5. Phase 3: Backend Development**

**Maqsad:** modelni API ko‘rinishida ishlatish.

Ishlar:

- FastAPI project.
- PostgreSQL schema.
- Authentication.
- Workspace management.
- Inference service.
- Prediction history.
- File upload.
- Batch worker.
- Analytics endpoints.
- Error handling.
- API documentation.

\<badge color="success">Acceptance criteria\</badge>

- API ishlaydi.
- Model restartdan keyin to‘g‘ri yuklanadi.
- Prediction natijalari database'da saqlanadi.
- Batch job ishlaydi.
- Auth va permissions tekshirilgan.
- Core API testlari o'tadi.

## **14.6. Phase 4: Frontend Development**

**Maqsad:** professional UI/UX yaratish.

Ishlar:

- Landing page.
- Authentication.
- App layout.
- Sidebar.
- Overview.
- Text analyzer.
- Batch analysis.
- Datasets.
- Analytics.
- Reports.
- Model Lab.
- Settings.
- Dark mode.
- Responsive design.

\<badge color="success">Acceptance criteria\</badge>

- Barcha MVP sahifalari ishlaydi.
- API bilan integratsiya mavjud.
- Loading, error, empty states bor.
- Desktop va mobile testdan o‘tgan.
- Dizayn komponentlari bir xil.
- Demo va real ma’lumotlar farqlangan.

## **14.7. Phase 5: Integration**

**Maqsad:** frontend, backend va ML tizimini birlashtirish.

Ishlar:

- API integration.
- Real model inference.
- Batch processing.
- Prediction history.
- Analytics aggregation.
- Model version mapping.
- Feedback flow.
- Report exports.

\<badge color="success">Acceptance criteria\</badge>

- Foydalanuvchi matn yuborib, real prediction oladi.
- CSV/XLSX to‘liq ishlaydi.
- Natijalar saqlanadi.
- Dashboard real ma’lumotdan quriladi.
- Prediction qaysi modeldan chiqqani ma’lum.
- Failed job va retry holatlari ishlaydi.

## **14.8. Phase 6: Quality Assurance**

**Maqsad:** xatolarni aniqlash va xavfsizlikni tekshirish.

Ishlar:

- ML regression tests.
- API tests.
- UI tests.
- Security review.
- Data leakage checks.
- Performance testing.
- Cross-browser testing.
- Error analysis.
- Documentation review.

\<badge color="success">Acceptance criteria\</badge>

- Critical testlar o'tgan.
- Hech qanday ma’lum critical blocker qolmagan.
- Inference latency o‘lchangan.
- Security va privacy checklist bajarilgan.
- Model cheklovlari hujjatlashtirilgan.

## **14.9. Phase 7: Deployment**

**Maqsad:** mahsulotni internet orqali ishlatish imkonini yaratish.

Ishlar:

- Docker images.
- Production configurations.
- CI/CD.
- Database migration.
- Environment variables.
- Staging.
- Production deployment.
- Health monitoring.
- README va demo video.

\<badge color="success">Acceptance criteria\</badge>

- Platformaga internet orqali kirish mumkin.
- Model ishlaydi.
- Database persistent.
- Login ishlaydi.
- Batch analysis ishlaydi.
- Error monitoring mavjud.
- Demo uchun namunaviy dataset bor.
- Setup qo‘llanmasi mavjud.

# **15. Muhim texnik risklar va yechimlar**

Bu yerda oldindan e’tibor berilishi zarur bo‘lgan muammolar qayd etiladi.

| Risk             | Muammo                               | Yechim                                    |
| ---------------- | ------------------------------------ | ----------------------------------------- |
| Class imbalance  | Bir klass ko‘p                       | Weighted loss, per-class metrics          |
| Incorrect labels | Noto‘g‘ri annotatsiya                | Human audit                               |
| Data leakage     | Bir xil matn train/test              | Deduplication va group split              |
| Domain shift     | Yangi sohaga yomon moslashish        | Domain-level evaluation                   |
| Code-switching   | Uzbek + Russian                      | Mixed-language test set                   |
| Cyrillic input   | Model lotinga mos                    | Fitrat bilan tekshirilgan transliteration |
| Sarcasm          | Kinoyani noto‘g‘ri talqin            | Separate robustness benchmark             |
| Overconfidence   | Noto‘g‘ri natijaga yuqori confidence | Calibration va abstention                 |
| Large files      | Server yuklamasi                     | Background workers                        |
| API abuse        | Haddan ortiq request                 | Rate limiting                             |
| Storage costs    | Katta fayllar                        | Retention va object storage               |
| Model failure    | Artifact yuklanmasligi               | Health/readiness checks                   |

## **15.1. UzEDSA bo‘yicha alohida ehtiyot chorasi**

Hozirgi UzEDSA dataset kartasida 304,364 ta yozuv bor, ammo to‘qqizta domen teng taqsimlanmagan: `general` domenining o‘zi 198,438 ta, `service` esa 5,911 ta. Dataset faqat bitta `train` split bilan berilgan. \<Cite refs={["turn455977view1","turn455977view3"]}/>

Bu nimani anglatadi?

Model umumiy matnlarni yaxshi o‘rganib, xizmat ko‘rsatish yoki ta’limga oid izohlarda yomonroq ishlashi mumkin.

Shuning uchun:

- Har bir domenning natijasini alohida o‘lchaymiz.
- Faqat umumiy Accuracy'ga qarab xulosa qilmaymiz.
- Kichik domenlar uchun alohida test to‘plami tuzamiz.
- Train va test orasida manba bo‘yicha izolyatsiyani tekshiramiz.
- Qo‘shimcha real data yig‘ishga imkon qoldiramiz.

## **15.2. Eng katta ilmiy risk**

Modelning mavjud datasetda yaxshi ishlashi uning real hayotdagi barcha o‘zbekcha izohlarni yaxshi tushunishini anglatmaydi.

Masalan:

"Juda zo‘r, yana 2 soat kutdim."

Bu gap kinoya bo‘lishi mumkin. Oddiy so‘zlar orqali tahlil qiladigan model buni Positive deb tasniflashi mumkin.

Bunday misollar uchun alohida error analysis yuritiladi.

# **16. Final Project Deliverables**

Loyiha tugaganida quyidagi natijalar tayyor bo‘lishi kerak.

## **16.1. Data deliverables**

- Raw dataset registry.
- Cleaned dataset.
- Final labeled dataset.
- Dataset versions.
- Dataset card.
- Data dictionary.
- Gold set.
- License inventory.
- Data quality report.
- Split manifest.

## **16.2. ML deliverables**

- Classical baseline.
- Transformer models.
- Training configs.
- Evaluation reports.
- Confusion matrices.
- Classification reports.
- Calibration analysis.
- Error analysis.
- Final model artifact.
- Model card.
- Inference pipeline.

## **16.3. Application deliverables**

- Landing page.
- Login/register.
- Dashboard.
- Text analyzer.
- Batch analysis.
- Dataset manager.
- Analytics.
- Reports.
- Model Lab.
- Settings.
- Responsive UI.
- Dark mode.

## **16.4. Engineering deliverables**

- FastAPI backend.
- PostgreSQL.
- Redis worker queue.
- Frontend.
- Docker.
- API documentation.
- Unit tests.
- Integration tests.
- E2E tests.
- CI/CD.
- Deployment.
- Monitoring.

## **16.5. Portfolio deliverables**

- Professional GitHub README.
- Architecture diagram.
- Demo video.
- Live deployment.
- Dataset documentation.
- Model comparison report.
- Screenshots.
- Development roadmap.
- Technical decisions documentation.
- Limitations and future work.

# **17. Ish rejasi va vaqt taqsimoti**

Sizning haftalik 20+ soatlik vaqtingizni hisobga olib, quyidagi reja dastlabki orientir sifatida taklif qilinadi. Bu majburiy deadline emas.

| Bosqich             | Taxminiy muddat |
| ------------------- | --------------- |
| Project foundation  | 3–4 kun         |
| Dataset engineering | 1–2 hafta       |
| ML research         | 1–2 hafta       |
| Backend             | 1 hafta         |
| Frontend va dizayn  | 1–2 hafta       |
| Integration         | 4–6 kun         |
| QA va deployment    | 4–6 kun         |

\<box border radius="lg" padding={3} gap={2}>\
&#x20; \*\*Umumiy reja\*\*\
&#x20; \<title size="2xl" tabularNums>8–10 hafta\</title>\
&#x20; \<text color="secondary" size="xs">Taxminan 160–200 soatlik rejalashtirish hajmi, real natijaga qarab o‘zgaradi.\</text>\
\</box>\


Eng ko‘p vaqt dataset sifati, ML tajribalari va modelni tekshirishga ajratiladi. Chunki chiroyli frontend yaratish mumkin, ammo sifatsiz model butun loyihaning qiymatini tushiradi.

# **18. Qat’iy loyiha qoidalari**

Quyidagi qarorlar loyiha davomida asosiy standart bo‘ladi.

**ML bo‘yicha:**

1. Accuracy yagona baholash mezoni bo‘lmaydi.
2. Test dataset training uchun ishlatilmaydi.
3. Dataset source va license ma’lum bo‘ladi.
4. Har bir model versiyasi qayd etiladi.
5. Model natijalari real experimentlardan olinadi.
6. Noaniq matnlar uchun alohida strategiya bo‘ladi.
7. Preprocessing original ma’noni buzmasligi kerak.

**Engineering bo‘yicha:**

1. Har bir modulning aniq vazifasi bo‘ladi.
2. Takrorlanadigan kodlar reusable qilinadi.
3. API validation majburiy.
4. Database migration ishlatiladi.
5. Har bir muhim funksiyaning testi bo‘ladi.
6. Secret va maxfiy ma’lumotlar Git'ga joylanmaydi.
7. README va texnik hujjatlar doim yangilanadi.

**Dizayn bo‘yicha:**

1. Barcha sahifalarda yagona design system.
2. Desktop va mobile responsive.
3. Har bir sahifada loading, empty va error holatlari.
4. Ranglardan tashqari matnli statuslar ham bo‘ladi.
5. Chart va jadvallarda real ma’lumotlar ishlatiladi.
6. Interfeys ortiqcha dekoratsiyalar bilan to‘ldirilmaydi.

**Open-source bo‘yicha:**

1. Tayyor kod ishlatilishidan oldin audit qilinadi.
2. Litsenziya tekshiriladi.
3. Original muallif ko‘rsatiladi.
4. Qaysi qismlar moslashtirilgani hujjatlashtiriladi.
5. Biz yaratgan yangi imkoniyatlar aniq ajratiladi.

# **19. Yakuniy mahsulot qanday darajada bo‘lishi kerak?**

Loyihaning yakuniy natijasini quyidagi mezonlar orqali baholaymiz.

| Yo‘nalish        | Kutiladigan natija                       |
| ---------------- | ---------------------------------------- |
| Data Engineering | O‘zbekcha dataset yaratish va boshqarish |
| NLP              | Uzbek text preprocessing                 |
| Machine Learning | Classical va transformer modellar        |
| Model Evaluation | To‘liq benchmark va error analysis       |
| Backend          | Ishlaydigan FastAPI                      |
| Frontend         | Professional SaaS dashboard              |
| Database         | To‘liq relational schema                 |
| API              | Hujjatlashtirilgan REST API              |
| DevOps           | Docker va CI/CD                          |
| Deployment       | Ochiq demo platforma                     |
| Documentation    | To‘liq texnik dokumentatsiya             |

## **19.1. Portfolio uchun asosiy ko‘rsatish nuqtalari**

Ish beruvchi loyihani ko‘rganda quyidagilarni tushunishi kerak:

- Siz faqat tayyor AI modelini ishlatmagansiz.
- Dataset yig‘ish va tayyorlash jarayonini tushunasiz.
- Labeling muammolarini hisobga olgansiz.
- Bir nechta modelni ilmiy usulda taqqoslagansiz.
- Modelni API orqali ishlata olasiz.
- To‘liq web application yaratgansiz.
- Xatolar, xavfsizlik va cheklovlarni hisobga olgansiz.
- Loyihani boshqa odam ham o‘rnatib, qayta ishga tushira oladi.

# **20. Birinchi ishni nimadan boshlaymiz?**

Men amalga oshirish tartibini quyidagicha belgilayman.

\<box border radius="lg" padding={3} gap={3}>\
&#x20; \<badge color="success">Boshlang‘ich ustuvor vazifa\</badge>\
&#x20; \*\*Phase 0 + Phase 1.1: Open-source va Dataset Audit\*\*\


Avval quyidagilarni bajarish kerak:

&#x20; \<list marker="number" gap={2}>\
&#x20;   \<list-item>\*\*Sizning mavjud GitHub loyihangizni audit qilish.\*\*\


`Abbos8/nlp-learning-projects` ichidagi notebook, preprocessing, fine-tuning va evaluation qismlarini tekshirish.

1. **UzEDSA datasetini to‘liq tekshirish.**

   Label distribution, domenlar, duplicates, matn sifati va licensing.
2. **Uzum datasetini audit qilish.**

   Rating va sentiment orasidagi moslik, noto‘g‘ri label'lar va takroriy yozuvlar.
3. **Fitrat va TahrirchiBERT integratsiyasini tekshirish.**

   Latin, Cyrillic, apostrophe va tokenization testlari.
4. **Yakuniy dataset schema va data pipeline'ni tasdiqlash.**
5. **UI/UX wireframe va design system tayyorlash.**

**Birinchi bosqichning natijasi:**

Kod yozishdan oldin bizda aniq manbalar ro‘yxati, reuse qilinadigan kodlar, dataset sifati hisoboti, arxitektura va dizayn spetsifikatsiyasi tayyor bo‘lishi kerak.

# **Yakuniy loyiha qarori**

**Uzbek Sentiment Intelligence** oddiy uch klassli sentiment classifier bo‘lib qolmaydi. U o‘zbek tiliga yo‘naltirilgan, mustaqil ML tadqiqoti va ishlaydigan SaaS platformasini birlashtirgan katta portfolio loyihasi bo‘ladi.

Biz uchta katta natijaga erishishni maqsad qilamiz:

1. **O‘zbek NLP:** o‘zimiz tekshirgan dataset va fine-tune qilingan model.
2. **ML Engineering:** takrorlanadigan trening, evaluation va inference tizimi.
3. **AI Product Engineering:** chiroyli, xavfsiz va haqiqiy ma’lumotlar bilan ishlaydigan web application.

Eng muhimi, loyihani faqat ishlayapti deb hisoblamaymiz. Modelning sifati o‘lchanishi, kod qayta ishga tushirilishi, ma’lumotlar manbasi tekshirilishi va mahsulotning barcha asosiy funksiyalari testdan o‘tishi kerak.

**Bu hujjat loyihaning asosiy master-specification hujjati sifatida qabul qilinadi.** Keyingi implementatsiya qarorlari ushbu spetsifikatsiyaga asoslanadi. O‘zgarishlar bo‘lsa, hujjatning tegishli versiyasi ham yangilanadi.

**Asosiy tashqi manbalar:**

| Resurs                            | Havola                                                                                                       |
| --------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| UzEDSA Dataset                    | [Hugging Face](https://huggingface.co/datasets/uznlp-uz/UzEDSA?utm_source=chatgpt.com)                       |
| Uzum Dataset                      | [Hugging Face](https://huggingface.co/datasets/risqaliyevds/uzbek-sentiment-analysis?utm_source=chatgpt.com) |
| TahrirchiBERT                     | [Hugging Face](https://huggingface.co/tahrirchi/tahrirchi-bert-base?utm_source=chatgpt.com)                  |
| Fitrat                            | [GitHub](https://github.com/tahrirchi/fitrat?utm_source=chatgpt.com)                                         |
| Sentiment benchmark               | [GitHub](https://github.com/sssplash6/uzbek-sentiment-analysis?utm_source=chatgpt.com)                       |
| Original Uzbek sentiment research | [GitHub](https://github.com/elmurod1202/uzbek-sentiment-analysis?utm_source=chatgpt.com)                     |
| Sizning oldingi NLP tajribangiz   | [GitHub](https://github.com/Abbos8/nlp-learning-projects?utm_source=chatgpt.com)                             |
| Kafka + Spark reference           | [GitHub](https://github.com/joetelila/Sentiment-analysis-using-kafka-spark?utm_source=chatgpt.com)           |

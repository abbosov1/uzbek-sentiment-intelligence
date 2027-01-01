# Uzbek Sentiment Intelligence

O‘zbekcha mijoz sharhlarini **ijobiy, salbiy va neytral** guruhlarga ajratadigan platforma. Do‘kon buyurtmalaridagi shikoyatlarni topish, xizmat haqida fikrlarni solishtirish va natijalarni jamoaga CSV, Excel yoki PDF qilib berish mumkin.

**[Bepul demoni ochish](https://abbosov-uzbek-sentiment-intelligence.static.hf.space/) · [Qisqa demo video](docs/demo/walkthrough.mp4) · [Namuna CSV](frontend/public/namuna.csv)**

![Demo ish maydonidagi haqiqiy tahlillar](docs/demo/dashboard.png)

## Bir daqiqada sinab ko‘rish

1. Ommaviy demoda “Xizmatdan umuman mamnun emasman” deb yozing va **Tahlil qilish**ni bosing. Uchta klass ehtimolligi chiqadi.
2. **Namuna CSV** orqali 12 qatorli faylni oling. Faylni yuklang, **matn** ustunini tanlang va fayl tahlilini boshlang.
3. Natijani CSV yoki Excel formatida saqlang. Uzun tahlilni **Bekor qilish** orqali to‘xtatib, tayyor bo‘lgan qatorlarni ham olishingiz mumkin. Demo brauzeringizda hisoblaydi va kompyuterimiz o‘chiq bo‘lganda ham foydalanish mumkin. [Space sahifasi](https://huggingface.co/spaces/abbosov/uzbek-sentiment-intelligence)

## To‘liq platformani ochish

Loyiha o‘rnatilgan ushbu kompyuterda quyidagi manzilni oching. **Demoni ochish** orqali 12 ta namuna bilan alohida ish maydoni yaratiladi. **Hisob ochish** orqali o‘zingizning doimiy ish maydoningizni yaratasiz. Tiklash kodini saqlab qo‘ying. [Lokal platforma](http://127.0.0.1:8765/) · [API hujjatlari](http://127.0.0.1:8765/api/docs)

| Imkoniyat | Ommaviy brauzer demosi | To‘liq platforma |
|---|---|---|
| Bitta matn, ishonch, CSV/XLSX import va eksport | Bor | Bor |
| Login, workspace va owner/analyst/viewer |  | Bor |
| Dataset versiyalari, worker, bekor qilish va qayta urinish |  | Bor |
| Tarixda qidirish, tekshiruv filtri, inson tuzatishi, statistika va PDF |  | Bor |
| Ishlash sharti | Brauzer va birinchi yuklanishda internet | Docker servislari ishlashi |

Yangi Linux kompyuterida Docker Engine, Docker Compose v2 va Python 3 kerak. Repository ildizida bajaring. Birinchi build bazaviy image va paketlarni oladi. Tayyor model repository ichida.

```bash
sh scripts/start.sh
```

Skript birinchi ishga tushganda tasodifiy baza parolini lokal .env fayliga yozadi. Keyingi ishga tushirishlarda mavjud image va ma’lumotlardan foydalanadi. Kodni yangilaganingizda `sh scripts/start.sh --build`, vaqtincha to‘xtatish uchun `docker compose stop` ishlatiladi. Mavjud frontend buildidan foydalanish uchun avval `npm ci --prefix frontend && npm run build --prefix frontend`, so‘ng `WEB_STAGE=web_prebuilt sh scripts/start.sh --build` bajaring.

## Model sifati

usi-cpu-v002 versiyasida trening to‘plami kengaytirildi. Avvalgi modelga nisbatan ichki test Macro F1 0.821 → 0.832, tashqi testda 0.583 → 0.588 bo‘ldi. Tanlash faqat validatsiya natijasiga asoslandi. [Taqqoslash](ml/reports/upgrade-comparison.json)


Ikki manbadan 656 515 ta yozuv tekshirildi. Production CPU modeli 379 321 ta korpus yozuvi va trening uchun yozilgan 378 ta qo‘shimcha misoldan o‘rgandi. Ichki 3 000 ta misolda accuracy **86.73%**, uch klassga teng vazn beruvchi Macro F1 **0.832**. Restoran va tibbiy xizmat haqidagi 1 800 ta tashqi misolda Macro F1 **0.588**. Bu domenlarda model ko‘proq ijobiy deb xato qiladi. Kinoya va inkorli matnda inson tekshiruvi ayniqsa muhim. [Model kartasi va taqqoslash](docs/MODEL_CARD.md) · [Korpus va inson belgilagan manbalar](docs/DATASET_CARD.md)

Tashqi muvozanatli proksi testda v002 POS deb baholagan 847 misolning 370 tasi (43.68%) haqiqiy NEG yoki NEU; NEG va NEU recall har biri 297/600 (49.5%). V003 servis adapterining in-domain natijasi umumiy yoki mustaqil ustunlikni isbotlamaydi. [Xatolar, kalibratsiya va yangi mustaqil baholash mezoni](docs/MODEL_CARD.md#tashqi-test-xatolari-va-v003-dalil-chegarasi-2027-01-01).

## Tekshiruvlar

CI frontend build, data/schema testlari, fayl hajmi, model versiyalari va retention regressiyalari, Compose, ikki workspace bilan API testlari va brauzer oqimlarini bajarishga sozlangan. Shu kompyuterda desktop va mobil viewport, Chromium va Firefox, CSV/XLSX import, qator xatolari, bekor qilish/qayta boshlash, barcha eksport formatlari va sessiyani tiklash tekshirildi. API va worker qayta ishga tushganda sessiya, fayl va navbatdagi 12 ta bashorat saqlangani sinovdan o‘tdi. [Avtomatlashtirilgan sinovlar](.github/workflows/verify.yml) · [Demo rasmlari](docs/demo/)

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r ml/requirements-replay.txt -r backend/requirements.txt httpx openpyxl playwright
.venv/bin/python -m unittest discover -s ml/tests -v
USI_TEST_URL=http://127.0.0.1:8765 .venv/bin/python -m unittest discover -s backend/tests -v
.venv/bin/playwright install chromium
.venv/bin/python -m scripts.smoke_ui http://127.0.0.1:8765
.venv/bin/python -m scripts.smoke_space https://abbosov-uzbek-sentiment-intelligence.static.hf.space/
```

## Kod va hujjatlar

| Qism | Joylashuv |
|---|---|
| Web, API, PostgreSQL, Redis va saqlash sxemasi | [Arxitektura](docs/ARCHITECTURE.md) |
| Korpusning kelib chiqishi va litsenziyalar | [Manba auditi](docs/audit/SOURCES.md) · [Data dictionary](docs/DATA_DICTIONARY.md) |
| Kuzatilgan data quality muammolari | [Audit](docs/audit/DATA_QUALITY.md) · [Avvalgi tajriba](docs/audit/NOTEBOOKS.md) |
| Trening, inference, kalibratsiya va baholash | [ML kodi](ml/src/) · [Qayta o‘qitish](docs/MODEL_CARD.md) · [Hisobotlar](ml/reports/) |
| REST API, migratsiya va worker | [Backend](backend/) |
| Next.js, TypeScript va UI | [Frontend](frontend/) |
| Bepul statik deploy | [Deploy qo‘llanmasi](infrastructure/README.md) |

## Keyingi versiya

Hozirgi versiya uch klassli sentimentni baholaydi. Keyingi tadqiqot uchun ajratilgan ichki 1 800 nomzodni ikki annotator bilan belgilash, ayniqsa tibbiy xizmat va inkorli sharhlarda xatoni kamaytirish, so‘ng o‘sha mustaqil to‘plamda yangi versiyani taqqoslash rejalashtirilgan. Aspect va emotion tahlili master-spetsifikatsiyada keyingi bosqichlar sifatida turadi. [Master-spetsifikatsiya](docs/PROJECT_SPEC.md)

## Inson va model baholarini solishtirish

Haftalik hisobotda uchala toifani qo‘lda belgilang. “Qo‘lda tekshirilgan gaplar bo‘yicha natija” ichida qamrov, xatolar matritsasi, precision, recall va Macro F1 chiqadi. Fikrni o‘zgartirsangiz, eski baho almashtiriladi.

Tekshiruv navbatida avval noaniq gaplar chiqadi. Tanlangan qism butun korpus sifatini ko‘rsatmaydi. Avvalgi hisobot va model o‘zgarmaydi. Tekshirilgan gaplarni qayta tahlildan oldin CSV faylga saqlang.

```bash
node --test test_review.mjs
```

Tasodifiy tanlama rejimi: har hisobotdan ko‘pi bilan 100 ta gap tanlanadi, modelning ishonchi yoki bahosi tanlovga ta’sir qilmaydi. Tanlama to‘liq belgilanguncha model natijalari panelda yashiriladi. Tanlovlar muammoli gaplar navbatidan ajratilgan; CSV da rejim va seed saqlanadi. Tanlama yakunlanmaguncha solishtirish bahosi va eksport ochilmaydi. Bu yangi model sifati emas; kichik tanlama yoki oldindan ko‘rilgan model baholari xulosani cheklaydi.

### Inkorli ifodalarni inson tekshiruviga yuborish (2026-12-27)

Matnda `yo‘q` (turli apostroflar bilan), `йўқ`, `emassan` yoki `emassiz` kabi ifodalar bo‘lsa, server va brauzer inson tekshiruvini tavsiya qiladi. Bu avtomatik salbiy baho emas: masalan, «gap yo‘q» ijobiy fikr ham bo‘lishi mumkin. Model ehtimolliklari, klassi va vaznlari o‘zgarmaydi. Mualliflik regressiya misollari mustaqil real korpus sifatida ishlatilmaydi.

Yangi mustaqil baholash uchun manbalar qayta tekshirildi:

- [Kuriyozov va boshqalar (2019)](https://huggingface.co/datasets/elmurod1202/uzbek-sentiment-analysis/blob/main/README.md): 4 300 qo‘lda belgilangan Google Play sharhi, faqat ikki klass; muallif foydalanishni taklif qiladi, ammo standart dataset litsenziyasi va mirror huquq zanjiri noaniq.
- [Mengliev 2025, v2](https://doi.org/10.17632/p58597ygp5.2): CC BY 4.0, 4 676 ikkilik gap, manba va mustaqil inson annotatsiya protokoli yetarlicha tasdiqlanmagan.
- [LASQ](https://doi.org/10.1007/s44443-026-00701-x): 3 064 o‘zbekcha matnda ekspertlar tekshirgan aspektli anotatsiyalar; [repository](https://github.com/azhar520/LASQ) ildizida dataset litsenziyasi tasdiqlanmadi.
- [Saidov v3](https://doi.org/10.17632/y2d5pcyrzz.3): sintetik gaplar, haqiqiy mijoz sharhi benchmarki emas.

Bu nomzodlar yuklanmagan, yangi gold test sifatida ishlatilmagan. Yangi natija e’lon qilishdan oldin kelib chiqishi va qayta foydalanish huquqi tasdiqlangan, uch klassli mustaqil inson belgilari hamda trening va validatsiya matnlari bilan exact/near overlap auditi talab qilinadi. Avvalgi tashqi test natijasi yangi mustaqil benchmark emas.

### Brauzerda natijani kiritilgan matnga bog‘lash (2026-12-28)

Matn o‘zgarsa, oldingi sentiment natijasi va xato xabari o‘chiriladi. Kechikkan javob boshqa matnga tegishli bo‘lsa, ko‘rsatilmaydi. Fayl yoki tanlangan ustun o‘zgarsa, eski jadval va eksport bloklanadi; qayta tahlil zarur. Bekor qilingan jarayonning tayyor qatorlari aynan shu fayl va ustun o‘zgarmaguncha eksport qilinishi mumkin.

`node --test test_demo_state.mjs` statik demoning uchala kod nusxasini va kechiktirilgan worker javoblari bilan haqiqiy UI handlerlarini tekshiradi. Bu natijalarni noto‘g‘ri matn yoki ustunga bog‘lashni oldini oladi; model vaznlari, ehtimolliklari va sifat metrikalari o‘zgarmagan. Haqiqiy paketlangan brauzer smoke sinovida matnni tahrirlash, ikki ustunli CSV tahlili va ikkinchi ustunning eksporti ham alohida tekshiriladi.

Telefon raqami uchun modelga beriladigan niqob saqlanadi; aslida faqat kirillcha sharhda qo‘shimcha inkor yoki qarama-qarshi fikr sababini tekshirishda aniqlangan telefon o‘rniga bo‘sh joy qo‘yiladi. Aralash yozuv ogohlantirishi va model bahosi o‘zgarmaydi. CSV/XLSX asl matnni saqlaydi (anonimlashtirmaydi). Ikkala brauzer modelining haqiqiy vaznlari bilan juft sinov: `python -m scripts.smoke_phone_review` (Playwright Chromium va manifestdagi amaldagi aktivlar kerak).

### Haftalik hisobotning joriy kirishga bog‘lanishi

Haftalik hisobotda sharhlar matni o‘zgarsa, boshqa CSV tanlansa yoki namuna bilan almashtirilsa, avvalgi yig‘ma natijalar, ustuvor va tasodifiy qo‘lda tekshiruvlar hamda CSV eksportlari o‘chadi; avvalgi tekshiruvni saqlash uchun kirishni almashtirishdan oldin uni eksport qiling. Kechikkan fayl o‘qilishi yoki worker javobi yangi kirishga tegishli bo‘lmasa, hisobot yoki xato xabarini tiklamaydi. Joriy kirish bilan natija, tanlama, tekshiruv va eksport ishlashi o‘zgarmadi. Bu reliz model vaznlarini yoki sifat metrikalarini o‘zgartirmaydi. `python -m scripts.smoke_trends_state` asl v003 bilan juft native brauzer sinovida o‘zgarmagan eksportlar va boshqariladigan kechikishlar bilan kirish chegaralarini tekshiradi.

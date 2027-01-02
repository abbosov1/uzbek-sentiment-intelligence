# Uzbek Sentiment Intelligence · web

[Online demo](https://abbosov-uzbek-sentiment-intelligence.static.hf.space/) · [ML Studio](https://abbosov-ml-portfolio.static.hf.space/lab.html#reviews) · [GitHub](https://github.com/abbosov1/uzbek-sentiment-intelligence)

Sharhlarni jumlalar bo‘yicha baholang. Mavzularni solishtiring va haftalik hisobotni yuklab oling.

Classify feedback, compare topics and download weekly sentiment reports.

### Haftalik hisobot qamrovi

- Haftalik ulush `reviews.csv`dagi POS/NEG/NEU baholangan **qismlar** sonidan hisoblanadi, asl sharhlar sonidan emas. Mavzu hisobida bir qism bir nechta mavzuga kirishi mumkin. Qo‘lda tanlama ham baholangan qismlardan olinadi.
- `coverage.csv` qo‘shimcha eksporti har bir mantiqiy kirish sharhi uchun sanani, haftani, importdan keyingi matnning UTF-16 uzunligini, tahlilga ajratilgan prefiks uzunligini (maksimum 1 200), kesilgan kod birliklarini va baholangan/o‘tkazilgan qismlar sonini beradi. `source_row` 1 dan boshlanadi; bo‘sh satrlar olib tashlanganidan keyingi yozuv raqami, CSV faylining fizik satr raqami emas. `first_scored_fragment` va `last_scored_fragment` 1 dan boshlangan `reviews.csv` ma’lumot qatorlarining oraliq indekslari; baho bo‘lmasa ikkalasi bo‘sh. Bo‘sh ajratkich natijalari hisoblanmaydi, 1–2 birlikli bo‘sh bo‘lmagan qismlar `skipped_short_fragments`, POS/NEG/NEU bo‘lmagan model natijalari `unscored_model_fragments` sifatida qayd etiladi. `method=weekly-fragments-v1` avvalgi ajratish usulini belgilaydi.
- Faqat baholanmagan qismlari bor haftalar qamrov jadvalida ko‘rinadi, ammo ularga sun’iy 0% salbiy ulush berilmaydi. Barcha sharhlar bahosiz bo‘lsa, faqat qamrov saqlanadi. Xato yoki kirishning almashtirilishi oldingi eksportni saqlab qolmaydi. Mavjud `reviews.csv`, `weekly.csv`, `checked-*.csv` ustunlari va qiymatlari o‘zgarmaydi; `coverage.csv`ni ular bilan birga saqlang.
- Qamrov to‘liq semantik tahlilni anglatmaydi: avvalgi ajratish qoidasi tinish belgilari va ayrim bog‘lovchilarni olib tashlaydi. Lotin/kirilldagi qarama-qarshilik va o‘nlik nuqta/vergul uchun ajratish farqi alohida tekshirilishi kerak; bu o‘zgarishda segmentatsiya yoki model vaznlari o‘zgartirilmagan.

## Run the web app

Python 3.11+ and curl are sufficient. Run from the repository root.

```bash
./start-web.sh
```

Open http://127.0.0.1:8915/ in a recent browser. Ctrl+C stops this server. To change the port use `PORT=9000 ./start-web.sh`. Windows users can run `python serve_web.py`.

Large browser assets live outside Git. The launcher retrieves missing assets on demand from [the manifest](web-assets.json) and checks SHA-256. `./start-web.sh --prepare` downloads and verifies the declared files in advance. Third-party models, maps and voice services loaded directly by browser code can still require an internet connection. The server listens on loopback only. The demo processes inputs in the browser. Optional browser speech recognition can use the platform's voice service.

See [webapp/README.md](webapp/README.md) for deployment notes and credits.

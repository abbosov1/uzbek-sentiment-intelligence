# Uzbek Sentiment Intelligence

O‘zbekcha mijoz fikrlarini POS, NEG va NEU bo‘yicha tahlil qilish uchun ML tadqiqoti va SaaS platformasi. **Joriy natija — master-spetsifikatsiyaning 20-bo‘limidagi Phase 0 + Phase 1.1.** Repository’da haqiqiy dataset auditi, tokenizer sinovlari, arxitektura va ochib ko‘riladigan o‘nta UI wireframe bor.

**[Audit hisobotini o‘qish](docs/audit/DATA_QUALITY.md) · [Wireframe’ni ochish](docs/design/index.html) · [Master-spetsifikatsiya v1.0](docs/PROJECT_SPEC.md)**

## Audit natijasi

| O‘lchov | UzEDSA | Uzum Market |
|---|---:|---:|
| Raw yozuvlar | 304 364 | 352 151 |
| Noyob normalizatsiya kalitlari | 295 354 | 235 054 |
| Bir nechta manba label/rating uchragan guruh | 2 058 | 3 227 |
| Uch klass uchun alohida ko‘rib chiqiladigan label | 4 008 MIX | 15 801 fair |

Avvalgi binary tajribaning split tartibi qayta bajarilganda 3 200 test qatorining 652 tasidagi matn treningda ham topildi. Shu asosda yangi protokolda guruhlash splitdan oldin bajariladi. [Notebook auditi va cheklovlar](docs/audit/NOTEBOOKS.md)

## Lokal ishga tushirish

Wireframe uchun docs/design/index.html faylini brauzerda oching. Internet va backend talab qilinmaydi. Dataset va Analytics sahifalari audit sonlarini ko‘rsatadi. Analyzer va login ilova maketlaridir.

Audit Linux x86_64 va Python 3.12 muhitida tekshirildi. Birinchi marta manbalarni olish uchun internet, Git va uv kerak. Buyruqlarni repository ildizidan bajaring.

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r ml/requirements-replay.txt
.venv/bin/python -m scripts.fetch_sources
.venv/bin/python -m scripts.audit
.venv/bin/python -m scripts.probe_nlp
.venv/bin/python -m scripts.replay_split
.venv/bin/python -m unittest discover -s ml/tests -v
```

Faqat korpus va tokenizer uchun ml/requirements-audit.txt yetarli. Qayta yuklashda mavjud raw faylning checksum’i tekshiriladi. Sifat hisoboti kodidagi near-duplicate qidiruvi taxminiy. Noto‘g‘ri hash yoki noma’lum manba labeli hisoblashni to‘xtatadi.

| Natija | Joylashuvi |
|---|---|
| Raw TSV/Parquet | ml/data/raw/source/revision/ ichida, Git’dan tashqarida |
| Seed 42 bo‘yicha screening namunasi | ml/data/interim/screening-sample.csv, faqat lokal |
| Sonlar, domen × label va matn sifati | [corpus-profile.json](ml/reports/corpus-profile.json) |
| Fitrat, token ID’lari va regression checks | [tokenizer-probe.json](ml/reports/tokenizer-probe.json) |
| Avvalgi splitning overlap hisobi | [previous-split.json](ml/reports/previous-split.json) |

## Repository xaritasi

| Joy | Tarkib |
|---|---|
| docs/audit | [Manbalar va litsenziyalar](docs/audit/SOURCES.md), notebook qarorlari, sifat hisoboti |
| docs | [Arxitektura va roadmap](docs/ARCHITECTURE.md), [data dictionary va pipeline](docs/DATA_DICTIONARY.md), [design system](docs/DESIGN_SYSTEM.md) |
| docs/design | Oflayn ko‘riladigan UI maketlari |
| ml/configs, ml/src, ml/tests | Pinned manbalar, o‘qish, normalizatsiya va audit regression testlari |
| ml/reports, scripts | Hisoblangan natijalar, download, audit, tokenizer sinovi va replay buyruqlari |
| frontend, backend, infrastructure | Keyingi fazalar uchun komponent chegaralari va qabul mezonlari |

## Tekshiruvlar

Python 3.12 da 8 ta regression va schema testi o‘tdi. Ikkinchi to‘liq ishga tushirishda uchta JSON hisobot va 72 qatorli screening namunasi avvalgi bajarilish bilan baytma-bayt mos keldi. Chromium’da 10 sahifa 375, 768, 1280 va 1440 px kengliklarda ochildi. Manba filtri, diagramma qiymatlari, matn hisoblagichi, rejim almashishi va hisobot havolalari tekshirildi. [Desktop ko‘rinishi](docs/design/datasets-desktop.png) · [Mobil ko‘rinish](docs/design/datasets-mobile.png)

## Git va keyingi bosqich

main uchun o‘zgarishlar qisqa mavzuli branch va PR orqali ko‘rib chiqiladi. Dataset yoki preprocessing o‘zgarsa manifest, test va hosila hisobot bir o‘zgarishda yangilanadi. Manba e’lon qilgan revision yangi bo‘lsa eski raw nusxa saqlanadi. Raw matnlar, artefaktlar, virtual muhit va credentiallar Git’dan tashqarida qoladi. Lokal audit uchinchi tomon kodlari va korpuslariga tegishli litsenziyalarni o‘zgartirmaydi.

Keyingi dataset_v001 uchun konfliktlarni annotatsiya qilish, tasdiqlangan near-duplicate guruhlar, mustaqil gold set va izolyatsiyalangan split manifesti kerak. Model sifat ko‘rsatkichlari shundan keyingi trening va evaluationdan olinadi. API, worker va deployment keyingi implementatsiya fazalariga tegishli.

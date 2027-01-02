# Loyiha yangiliklari

## 2027-01-02 · Haftalik hisobotda kirish qamrovi

Oldingi model chaqiruvlari va CSV natijalari saqlangan holda, har ishga tushirishda kesilgan sharhlar, bahosiz sharhlar, qisqa va toifasiz qismlar sanaladi. Qamrov jadvali nol baholi haftalarni ham ko‘rsatadi. Alohida `coverage.csv` eksporti mantiqiy sharh raqamini va `reviews.csv`dagi qism raqamlari oralig‘ini bog‘laydi. Salbiy ulush va audit tanlamasi asl sharhlar emas, baholangan qismlar bo‘yicha.

10 ta sun’iy sharhda ikki yozuvdagi `lekin`/`лекин`, 4,5 va 3.5%, uzun matnning kesilgan davomi, qisqa va toifasiz qismlar tekshirildi. [WEB.md](WEB.md#haftalik-hisobot-qamrovi) eksport sxemasini tushuntiradi. `scripts.smoke_trends_state` haqiqiy Chromiumda avvalgi uch CSV va nazoratli model chaqiruvlarini solishtiradi. Bu yangi segmentatsiya yoki model aniqligi emas.

## 2027-01-01 · Sentiment modeli sifat dalillarining chegarasi

Saqlangan tashqi confusion matritsasidan POS ustuni 157 + 213 + 477 = 847, shundan NEG/NEU 370 (43.68%). Bir xil oldingi va joriy v002 gold checksumida NEU precision va tashqi ECE/Brier yomonlashgani hujjatlashtirildi; v003 uchun faqat in-domain yig‘ma metrikalar bor, klass/domen, kalibratsiya va mustaqil split dalillari yetishmaydi. [Model kartasi](docs/MODEL_CARD.md#tashqi-test-xatolari-va-v003-dalil-chegarasi-2027-01-01) aniq hisobotlar va ikki annotatorli yangi muzlatilgan test mezonini beradi. Faqat manba hujjatlari; model, kod, ma’lumot, metrika fayllari va HF o‘zgarmadi. Lokal shaxsiy HTML nashri bu muhitda bajarilmagan.

## 2026-12-31 · Telefon niqobi va kirillcha tekshiruv sababi

Masalan, `Мен мамнун эмасман. +998 00 000 00 00` (sun’iy raqam): telefon niqobi oldingidek modelga beriladi, lekin inkor/qarama-qarshilikni tekshirishda faqat telefon o‘rniga bo‘sh joy qo‘yilgan alohida matn ishlatiladi. Asl matnda lotin harfi bo‘lsa, eski qoidalar saqlanadi. Lokal Python modelida avvalgi aralash yozuv ogohlantirishi ham saqlanadi va Fitrat tanigan o‘zbekcha kirill matnida qo‘shimcha sabab chiqadi.

`node --test test_review.mjs test_demo_state.mjs`, `python -m unittest discover -s ml/tests -v` va `python -m scripts.smoke_phone_review` bilan tekshiring. Brauzer sinovi ikkala amaldagi modelning nazorat summali fayllarida eski/yangi natijalarni solishtiradi. Model vaznlari, xususiyatlar, ehtimolliklar va eksport ustunlari o‘zgarmaydi; eksport asl kiritilgan matnni saqlaydi, anonimlashtirilgan fayl emas. Bu model aniqligi bo‘yicha yangi baho emas. Shaxsiy kompyuterdagi HTML yangilanishi bajarilmagan.

## 2026-12-26 · Inson va model baholarini solishtirish

Haftalik hisobotda uchala toifani qo‘lda belgilang. “Qo‘lda tekshirilgan gaplar bo‘yicha natija” ichida qamrov, xatolar matritsasi, precision, recall va Macro F1 chiqadi. Fikrni o‘zgartirsangiz, eski baho almashtiriladi.

Tekshirish uchun `node --test test_review.mjs` buyrug‘ini bajaring. Tekshiruv navbatida avval noaniq gaplar chiqadi. Tanlangan qism butun korpus sifatini ko‘rsatmaydi. Avvalgi hisobot va model o‘zgarmaydi. Tekshirilgan gaplarni qayta tahlildan oldin CSV faylga saqlang.

## 2026-12-22 · Amaliy sinov

Haftalik hisobotda kam ishonchli gaplarni tekshiring. To‘g‘ri bahoni tanlang va yangi belgilarni CSV faylga saqlang. Model avtomatik o‘zgarmaydi.

Brauzerda 320, 390 va 1 300 px kengliklarda sinov o‘tdi. Model qayta o‘qitilmadi.

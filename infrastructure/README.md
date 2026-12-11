# Deploy

Lokal platforma Compose bilan ishlaydi. PostgreSQL, Redis va yuklangan fayllar alohida named volume’larda saqlanadi. `docker compose stop` servislarni to‘xtatadi, `docker compose up -d` ularni mavjud ma’lumotlar bilan qayta ochadi. `pg_dump` va fayl volume’ini birga zaxiralash orqali workspace ma’lumotlarini ko‘chirish mumkin.

Hugging Face Static Space kontenti oldindan belgilangan ro‘yxatdan tayyorlanadi. Asosiy repodan uni qayta yaratish buyruqlari quyida.

```bash
npm ci --prefix infrastructure/space
python -m scripts.publish_space
python -m http.server 8768 --bind 127.0.0.1 --directory .cache/public-space
```

Tayyorlangan katalogni avval `python -m scripts.smoke_space http://127.0.0.1:8768` yordamida tekshiring. Space’ga yozish huquqi bor hisob bilan `python -m scripts.publish_space --publish` ruxsat etilgan fayllarni yuklaydi. GitHub Actions orqali qo‘lda deploy qilish uchun huggingface muhitiga HF_TOKEN secret’i kiritiladi. [Ommaviy Space](https://huggingface.co/spaces/abbosov/uzbek-sentiment-intelligence)

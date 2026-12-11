# Ishlayotgan platforma arxitekturasi

```mermaid
flowchart LR
    U[Brauzer] --> A[FastAPI va Next.js statik sahifalari]
    A --> P[(PostgreSQL)]
    A --> Q[(Redis / RQ)]
    A --> F[(Fayl volume)]
    Q --> W[Batch worker]
    W --> F
    W --> P
    A --> M[usi-cpu-v001]
    W --> M
    H[Hugging Face Static Space] --> B[Brauzer Web Worker]
    B --> J[JS model va ExcelJS]
```

## Ma’lumot oqimi

FastAPI yuritadigan bitta origin UI va API’ga xizmat qiladi. Next.js sahifalarni build vaqtida eksport qiladi. API boshlanganda modelning SHA-256 summasini tekshiradi va uni xotiraga yuklaydi. Bitta sharh sinxron tahlil qilinadi. CSV/XLSX fayli tekshirilgach, PostgreSQL’da versiya va checksum, fayl volume’da server tayinlagan kalit saqlanadi. Versiyaga biriktirilgan batch matn ustunini va model versiyasini saqlaydi.

RQ worker faylni 64 qatorlik qismlarga bo‘lib tahlil qiladi. Natijalar va hisoblagichlar bir tranzaksiyada yoziladi. Worker uzilishdan keyin navbatdagi saqlangan qator raqamidan davom etadi. Redis lock bir job ustida ishlashni muvofiqlashtiradi. Worker navbat xabari yetib bormagan joblarni bazadan qayta topadi. Qator raqamiga unique constraint qo‘yilgan. Yaroqsiz qatorlar qolgan faylni to‘xtatmaydi.

## Hisob va saqlash

Sessiya tokenining hashi serverda, token brauzerning HttpOnly cookie’sida turadi. O‘zgarish kirituvchi autentifikatsiyalangan so‘rovlar CSRF token talab qiladi. Parollar Argon2 yordamida hashlanadi. Ro‘yxatdan o‘tilganda berilgan tiklash kodi bir martalik. Owner a’zolarni boshqaradi, analyst yozadi, viewer o‘qiydi. Har bir mehmon alohida workspace oladi.

PostgreSQL hisoblar, a’zolik, sessiyalar, dataset versiyalari, batchlar, bashoratlar, tuzatishlar, hisobotlar va audit amallarini saqlaydi. Manba fayllari va tayyor eksportlar Docker volume’da turadi. Tarixdagi matnda email va +998 telefonlar niqoblanadi. Yuklangan asl fayl saqlash muddati davomida asl ko‘rinishda turadi. Worker eskirgan fayllar va yozuvlarni davriy tozalaydi. Demo hisobining muddati bir kun. Tashkent vaqti sana filtrlarida ishlatiladi.

## Ishlash holati

`GET /health` jarayonni, `GET /ready` esa baza, Redis, worker signali va faol modelni tekshiradi. API hujjatlari `/api/docs` manzilida. Job tafsilotlari va versiya UI orqali ko‘rinadi. Loglarni ko‘rish uchun `docker compose logs --tail 100 api worker` buyrug‘ini ishlating.

## Bepul ommaviy demo

Hugging Face statik HTML, JS va model koeffitsiyentlarini tarqatadi. Web Worker so‘z va belgi n-grammalari, TF-IDF, chiziqli ballar va softmax hisobini qurilmada bajaradi. ExcelJS fayllarni brauzerda o‘qiydi va yozadi. Backend Fitrat orqali tilni aniqlaydi. Brauzer yozuvga qarab transliteratsiya qiladi. Ruscha va aralash matnlarda natija farqlanishi mumkin. Hisoblar, umumiy jamoa tarixi va PDF to‘liq platformada ishlaydi.

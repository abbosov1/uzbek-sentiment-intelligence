# Interfeys dizayni va wireframe

Lokal HTML maketi o‘nta sahifani bog‘laydi. Katalogda haqiqiy snapshot sonlari, Analitika sahifasida UzEDSA annotatsiyalari ko‘rsatilgan. Model Lab eksperimentlarni o‘lchov kutilayotgan holatda ko‘rsatadi. Ma’lumotlar maketga shu audit sanasi uchun kiritilgan. Ularni yangilashda JSON profiliga mosligi tekshiriladi. [Wireframe’ni ochish](design/index.html) · [Audit profili](../ml/reports/corpus-profile.json)

[Desktop maketi, 1440 px](design/datasets-desktop.png) · [Mobil maket, 375 px](design/datasets-mobile.png)

## Navigatsiya va sahifalar

| Sahifa | Asosiy vazifa va layout | Holat yoki chiqish |
|---|---|---|
| Landing | Hero, ikki CTA, jarayon, mahsulot preview’siga o‘tish | Matn tahlili yoki dataset katalogi ochiladi |
| Authentication | Login/register formasi, email, password, tasdiqlash | Ishchi versiyada validation, expired reset link va login feedback. Maketda credential kiritish yopiq |
| Overview | Davr, dataset, domen va model filtrlari. KPI, trend, low-confidence va tarix | Yangi workspace birinchi tahlil uchun CTA ko‘radi |
| Analyzer | Chapda 5 000 belgili maydon va hisoblagich. O‘ngda label, ehtimolliklar, model va latency | Bo‘sh, yuborilmoqda, limit, unsupported language, 503, NEEDS_REVIEW va natija |
| Batch | Fayl tanlash, schema preview va matn ustuni. Keyin job progress va qator natijalari | UPLOADED → VALIDATING → QUEUED → PROCESSING → COMPLETED. FAILED, CANCELLED yoki PARTIALLY_COMPLETED uchun sabab, mos bo‘lsa retry |
| Datasets | Manba/version reyestri, qatorlar, taqsimot, missing va duplicate, preview | Manba tanlansa label ma’nosi va denominator birga almashadi |
| Analytics | Manba/domen taqqoslash, trend, confidence va keyword chastotasi | Sana noma’lum bo‘lganda vaqt trendini bo‘sh saqlash. Manba annotatsiyasi aniq belgilangan |
| Reports | Scope va davr, yaratilgan vaqt, model versiyasi, yuklash | MVP CSV/XLSX. V1 PDF. Maket lokal audit JSON’larini ochadi |
| Model Lab | Model × dataset version × run, metrikalar va confusion matrix | Bir xil test manifestli runlar solishtiriladi. O‘lchov bo‘lmasa matnli holat |
| Settings | Profil, workspace, tema, til, retention, rol | Rolga mos amallar. O‘chirish scope va ta’siri bilan tasdiqlanadi |

Asosiy yo‘l Landing → Authentication → Overview → Analyzer yoki Batch → Analytics → Reports. Katalog → manba → label taqsimoti tadqiqot yo‘lini beradi. Mobil navigatsiyada ish maydoni drawer orqali ochiladi.

## Tokenlar

| Vazifa | Yorug‘ | Tungi |
|---|---|---|
| Fon / karta | #F7F8FC / #FFFFFF | #101625 / #192236 |
| Matn / ikkilamchi matn | #182230 / #566477 | #EDF0FA / #B1BDD0 |
| Primary / hover | #635BDB / #5149C6 | #B2ADFF / #C5C1FF |
| Border | #E5E7EF | #334157 |
| Positive / negative / neutral / mixed | #159B72 / #DC5A62 / #8792A5 / #A98AC6 | Shu ranglar grafik belgilarida, matn semantik ink rangida |
| Sidebar | #19213B | #11182A |

Inter yoki Geist, keyin Noto Sans va system fallback. Sahifa sarlavhasi 24–30 px, bo‘lim 18–20 px, matn 14–16 px. Jadval hamda KPI raqamlari tabular. 8 px asosiy spacing, kartalarda 12–16 px radius, desktopda 248 px sidebar, 68 px header, 32 px content padding va 1440 px maximum content. 900 px va kichik ekranda drawer, 650 px va kichik ekranda bitta asosiy ustun. 375 px ekranda jadval o‘z konteyneri ichida suriladi.

## Komponent shartnomalari

- StatCard o‘lchov nomi, qiymat, hisoblash scope’i va davrini oladi. ChartCard har bir labelning soni va ulushini matn sifatida ham ko‘rsatadi.
- PredictionResult label, uch ehtimollik, confidence, status, model va vaqtni qabul qiladi. NEEDS_REVIEW holatida izoh va feedback amali birga chiqadi.
- DataTable sarlavhalar, sort/filter, pagination va bo‘sh natijani qo‘llaydi. Upload preview’da raw ustun tanlash natijasi yuborishdan oldin ko‘rinadi.
- Ishchi API komponentlarida loading skeleti, sababi ko‘rsatilgan error, retry va empty CTA bo‘ladi. So‘rov davomida qayta yuborish tugmasi bloklanadi. Natija kelganda screen reader live region yangilanadi.
- Har bir field label bilan, sahifa bitta ko‘rinadigan h1 bilan, nav aria-current va klaviatura focus bilan beriladi. Chart rangi label va son bilan juft keladi. Dark tema semantik ranglarni almashtiradi.

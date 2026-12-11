# Arxitektura va texnik qarorlar

MVP bitta versiyalanadigan **FastAPI modular monolith** va alohida batch worker sifatida quriladi. Web va worker bitta preprocessing/inference paketidan foydalanadi. Trening alohida research muhitida bajariladi. Quyidagi diagramma implementatsiya uchun qabul qilingan loyiha sxemasi.

```mermaid
flowchart LR
  Browser["Next.js / TypeScript"] --> API["FastAPI · session + workspace RBAC"]
  API --> Infer["Preprocessing va inference"]
  API --> DB[("PostgreSQL")]
  API --> Store["S3-compatible storage"]
  API --> Queue[("Redis navbati")]
  Queue --> Worker["Batch worker"]
  Worker --> Infer
  Worker --> DB
  Worker --> Store
  Train["Offline training / evaluation"] --> Registry["Model registry va versioned artefakt"]
  Registry --> Infer
```

| Qism | Mas’uliyat va chegara |
|---|---|
| Frontend | Next.js, TypeScript, Tailwind, shadcn/ui, Recharts. TanStack Query server state uchun, RHF + Zod formalar uchun. |
| Backend | FastAPI, Pydantic, PostgreSQL, SQLAlchemy va Alembic migratsiyalari. Auth, workspace, projects, datasets, inference, batches, analytics, reports, models, feedback, audit modullari. |
| Worker va storage | MVP uchun RQ + Redis, developmentda lokal S3-compatible MinIO. DB’da job holati va row natijasi, object storage’da upload va eksport. |
| ML | scikit-learn baseline, PyTorch/Transformers encoder qiyoslash. Har run dataset, split, mapping, kod, parametrlar va hardware bilan versiyalanadi. |
| Ishga tushirish | Compose’da web, api, worker, postgres, redis, storage. CI’da lint, test, typecheck va build. Staging va demo uchun deploy keyingi bosqichga tegishli. |

### API va saqlash

1. Session egasining workspace membershipi har bir query va yozuv uchun tekshiriladi. Owner a’zolar va sozlamalarni boshqaradi. Analyst tahlil, dataset va hisobot bilan ishlaydi. Viewer o‘qish huquqiga ega. Login uchun Argon2id, Secure/HttpOnly cookie va CSRF himoyasi rejalashtirilgan.
2. Bitta tahlil POST /api/v1/predictions orqali 1–5 000 belgili matn oladi. Server preprocessingdan keyin label, 3 ehtimollik, confidence, status, model va preprocessing versiyasi, latency hamda prediction_id qaytaradi. GET /api/v1/predictions/{id} shu workspace tarixi orqali o‘qiydi. PREDICTED yoki NEEDS_REVIEW chegarasi validationda tanlanadi.
3. Model startup vaqtida registry’dan checksum bilan yuklanadi. API va worker bir xil artefakt formatini o‘qiydi. /health process holatini, /ready model va zarur dependency’lar tayyorligini bildiradi. Model topilmasa inference 503 qaytaradi.
4. Batch upload POST /api/v1/batches. CSV/XLSX haqiqiy format, 10 MB, 50 000 qator va tanlangan text column bo‘yicha tekshiriladi. Batch va pinned model versiyasi DB’da yaratiladi, enqueue muvaffaqiyatsiz bo‘lsa pending job qayta jo‘natiladi. Worker yozuvlarni bo‘laklab saqlaydi. DB unique(batch_job_id, source_row_id) retry paytida takroriy predictionni cheklaydi. Holat va row errors GET /batches/{id} hamda /results orqali olinadi (prefiks /api/v1).
5. Overview/analytics faqat workspace filtrlari va saqlangan predictionlarni agregatsiya qiladi. Annotatsiya va classifier natijalari alohida ko‘rsatiladi. Hisobot filtrelar, vaqt zonasi, dataset va model versiyasi bilan qayta tiklanadi.
6. Upload, export va deletion workspace doirasida loglanadi. Raw matn, parol va token umumiy logga tushmaydi. Eksportda spreadsheet formulalari matn sifatida beriladi. Retention muddati workspace siyosatida belgilanadi. User sharhlari treningga o‘tishi uchun alohida ruxsat kerak.

### Relational model

users va workspaces orasidagi M:N bog‘lanish workspace_members va rol orqali ifodalanadi. Workspace → projects → datasets → dataset_versions → dataset_records. Datasetni boshqa projectga ulash kerak bo‘lsa explicit project–dataset link kerak bo‘ladi. training_runs dataset version va split manifestga, evaluations training runga, model_versions esa o‘sha run artefaktiga bog‘lanadi.

prediction_runs va batch_jobs pinned model_version_id va workspace_id ni saqlaydi. predictions prediction_run yoki batch, row ID va modelga tegishli. feedback asl prediction uchun alohida revision bo‘ladi. reports va audit_events workspace’ga tegishli. Fayl obyektlarida checksum, server yaratgan kalit va retention holati saqlanadi. Workspace bilan bog‘liq foreign keylar bir workspace ichidagi aloqani majburiy qiladi.

### Muvaffaqiyatni o‘lchash

| Bosqich | Natija va qabul tekshiruvi |
|---|---|
| 0 va 1.1 | Manbalar va litsenziyalar, qayta hisoblanadigan audit, schema, sinab ko‘rilgan tokenizer va navigatsiya maketi. |
| 1 davomi | Versioned cleaned/labeled korpus, inson tekshirgan gold, split checksumlari va cross-split leakage tekshiruvi. |
| 2 | EXP-001 majority, 002 TF-IDF LR, 003 Linear SVM, 004 TahrirchiBERT, 005 XLM-R, 006 mBERT. Bir xil protokolda kamida to‘rtta benchmark, Macro F1, klass recall, confusion matrix, calibration, gold, latency va error analysis. |
| 3–5 | Auth, scoped CRUD, matn inference, CSV/XLSX worker, tarix, analytics, UI va integratsiya. Restart, retry, permission va cross-workspace testlari. |
| 6–7 | ML regression, API/E2E, throughput va latency, cross-browser tekshiruv, migratsiya, monitoring, staging va persistent demo deployment. |
| V1 / V2 | V1’da PDF, jamoaviy boshqaruv va feedback correction. V2’da public API keys, streaming, aspect, emotion va sarcasm. |

MVP rollarini serverda tekshirish jamoa takliflari va rol boshqaruvi UI’sidan mustaqil. Modul va funksiyalar bo‘yicha to‘liq talablar master-spetsifikatsiyada saqlangan. [Master-spetsifikatsiya, §§2–14](PROJECT_SPEC.md)

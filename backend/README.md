# Backend

FastAPI, SQLAlchemy, Alembic va RQ ishlaydi. Lokal platformani repository ildizidan `sh scripts/start.sh` bilan oching. Interaktiv OpenAPI hujjatlari va tizim sxemasiga quyidan o‘ting. [API](http://127.0.0.1:8765/api/docs) · [Arxitektura](../docs/ARCHITECTURE.md)

Ikki vaqtinchalik hisob bilan integratsiya testini bajarish uchun Python muhitiga backend/requirements.txt paketlari, httpx va openpyxl o‘rnating. API, worker va bazalar ishga tushgach loyiha ildizidan bajaring.

```bash
USI_TEST_URL=http://127.0.0.1:8765 python -m unittest discover -s backend/tests -v
```

# Backend

FastAPI ilovasida auth/workspaces, datasets, inference, batch, analytics, reports va model registry bitta deploy qilinadigan backend ichida joylashadi. Birinchi vertikal kesim session → workspace scope → validation → model → saqlangan prediction → history oqimidir. API va worker bir xil pinned tokenizer, preprocessing va modeldan foydalanadi. PostgreSQL migration, ikki workspace bilan izolatsiya testi va model yuklanish testi birinchi kesimning qabul mezonlariga kiradi. [Arxitektura va endpointlar](../docs/ARCHITECTURE.md)

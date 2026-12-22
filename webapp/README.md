---
title: Uzbek Sentiment Intelligence
emoji: 💬
colorFrom: indigo
colorTo: blue
sdk: static
app_file: index.html
pinned: false
---

# Uzbek Sentiment Intelligence

On-device three-class sentiment inference for Uzbek customer feedback. This static research demo supports Latin and Cyrillic text and CSV/XLSX import and export. Individual texts and files are processed inside a browser worker. The full FastAPI application additionally provides accounts, persistent workspaces, history and asynchronous jobs.

The model uses word/character TF-IDF and calibrated linear scores. Uzbek Cyrillic is transliterated locally. The browser uses script routing, while the server also runs Fitrat language identification. Sarcasm, mixed opinions and unfamiliar domains may need human review. Measured internal and external results are shown in the app.

Training sources: [UzEDSA, Botir Elov and Ruhillo Alaev, CC BY 4.0](https://huggingface.co/datasets/uznlp-uz/UzEDSA) and [Uzum dataset, Riskaliev Murad, MIT in the dataset card](https://huggingface.co/datasets/risqaliyevds/uzbek-sentiment-analysis), plus authored service-language contrasts. Processing includes normalization, conflict exclusion, duplicate grouping and train-only feature estimation. Original source reviews are omitted from this distribution.

Independent evaluation uses unanimous human aspect labels from [UzABSA](https://aclanthology.org/2024.sigul-1.47/) and [UzMedSentiment v2](https://doi.org/10.17632/6yrswp74pd.2). Metrics describe a sentence-level proxy. Excel support uses ExcelJS by Guyon Roche and contributors under MIT.

The optional service adapter v003 uses 2,941 training examples including [Sanatbek restaurant reviews](https://huggingface.co/datasets/Sanatbek/Uzbek-restaurant-domain-sentiment-reviews). Its internal Macro F1 is 0.799 compared with 0.832 for the default. The 1,800-example service evaluation is in-domain. Some input still requires manual review.

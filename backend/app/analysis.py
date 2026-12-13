import csv
import io
import json
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import FileResponse
from openpyxl import Workbook
from pydantic import BaseModel, Field
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.app.auth import Access, access, audit, throttle, writer
from backend.app.database import (
    Batch,
    Feedback,
    Prediction,
    Report,
    ROOT,
    Version,
    database,
    utcnow,
)
from backend.app.datasets import scoped
from backend.app.jobs import prediction
from backend.app.storage import BLOBS, put
from ml.src.inference import predictor

router = APIRouter(prefix="/api/v1")


class Input(BaseModel):
    text: str = Field(min_length=1, max_length=5000)
    domain: str = Field(default="general", max_length=80)


class Correction(BaseModel):
    label: Literal["POS", "NEG", "NEU", "MIX"]
    note: str = Field(default="", max_length=500)


class Filters(BaseModel):
    q: str | None = Field(default=None, max_length=300)
    since: date | None = None
    until: date | None = None
    domain: str | None = None
    dataset_id: str | None = None
    model_version: str | None = None
    batch_id: str | None = None
    label: Literal["NEG", "NEU", "POS"] | None = None
    status: str | None = None


def clauses(wid, f):
    if f.since and f.until and f.since > f.until:
        raise HTTPException(422, "Sana oralig‘i teskari.")
    q = [Prediction.workspace_id == wid]
    if f.q and f.q.strip():
        q.append(Prediction.text.icontains(f.q.strip(), autoescape=True))
    # Product calendar days are Asia/Tashkent (UTC+5).
    if f.since and f.since > date.min:
        q.append(
            Prediction.created_at
            >= datetime.combine(f.since, datetime.min.time()) - timedelta(hours=5)
        )
    if f.until and f.until < date.max:
        q.append(
            Prediction.created_at
            < datetime.combine(f.until + timedelta(days=1), datetime.min.time())
            - timedelta(hours=5)
        )
    for attr in ("domain", "model_version", "batch_id", "label", "status"):
        if value := getattr(f, attr):
            q.append(getattr(Prediction, attr) == value)
    if f.dataset_id:
        q.append(
            Prediction.batch_id.in_(
                select(Batch.id)
                .join(Version)
                .where(Version.dataset_id == f.dataset_id, Batch.workspace_id == wid)
            )
        )
    return q


def display(p):
    return dict(
        id=p.id,
        prediction_id=p.id,
        text=p.text,
        domain=p.domain,
        created_at=p.created_at.isoformat() + "Z",
        batch_id=p.batch_id,
        row_no=p.row_no,
        is_demo=p.is_demo,
        **p.result,
    )


@router.post("/predictions", status_code=201)
def analyze(data: Input, a: Access = Depends(writer), db: Session = Depends(database)):
    text = data.text.strip()
    if not text:
        raise HTTPException(422, "Matn kiriting.")
    throttle("infer:" + a.workspace.id, 100, 60)
    result = predictor().predict([text])[0]
    p = prediction(
        a.workspace.id,
        text,
        data.domain.strip() or "general",
        result,
        is_demo=a.user.is_demo,
    )
    db.add(p)
    db.commit()
    return display(p)


def history(db, wid, f, offset, limit):
    q = clauses(wid, f)
    return dict(
        total=db.scalar(select(func.count()).select_from(Prediction).where(*q)),
        items=[
            display(p)
            for p in db.scalars(
                select(Prediction)
                .where(*q)
                .order_by(Prediction.created_at.desc(), Prediction.id)
                .offset(offset)
                .limit(limit)
            )
        ],
    )


@router.get("/predictions")
def recent(
    f: Filters = Depends(),
    offset: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    a: Access = Depends(access),
    db: Session = Depends(database),
):
    return history(db, a.workspace.id, f, offset, limit)


@router.get("/predictions/{id}")
def detail(id: str, a: Access = Depends(access), db: Session = Depends(database)):
    p = scoped(db, Prediction, id, a)
    feedback = db.scalars(
        select(Feedback)
        .where(Feedback.prediction_id == id)
        .order_by(Feedback.created_at.desc())
    ).all()
    return display(p) | {
        "feedback": [
            dict(label=f.label, note=f.note, created_at=f.created_at) for f in feedback
        ]
    }


@router.post("/predictions/{id}/feedback")
def correct(
    id: str,
    data: Correction,
    a: Access = Depends(writer),
    db: Session = Depends(database),
):
    p = scoped(db, Prediction, id, a)
    if not p.label:
        raise HTTPException(422, "Bu qator uchun bashorat yo‘q.")
    db.add(
        Feedback(prediction_id=id, user_id=a.user.id, label=data.label, note=data.note)
    )
    audit(db, a, "prediction.correct", id)
    db.commit()
    return {"ok": True}


@router.get("/batches/{id}/results")
def results(
    id: str,
    offset: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    a: Access = Depends(access),
    db: Session = Depends(database),
):
    b = scoped(db, Batch, id, a)
    rows = db.scalars(
        select(Prediction)
        .where(Prediction.batch_id == b.id, Prediction.workspace_id == a.workspace.id)
        .order_by(Prediction.row_no)
        .offset(offset)
        .limit(limit)
    )
    return {"total": b.done + b.failed, "items": [display(p) for p in rows]}


def overview(db, wid, f):
    q = clauses(wid, f) + [Prediction.label.is_not(None)]
    totals = Counter()
    domains = {}
    days = {}
    bands = Counter()
    n = 0
    s = 0.0
    review = 0
    sql = select(
        Prediction.label,
        Prediction.domain,
        Prediction.created_at,
        Prediction.confidence,
        Prediction.status,
    ).where(*q)
    for label, domain, created, c, status in db.execute(
        sql.execution_options(yield_per=2000)
    ):
        n += 1
        s += c
        review += status == "NEEDS_REVIEW"
        totals[label] += 1
        domains.setdefault(domain, Counter())[label] += 1
        days.setdefault(str((created + timedelta(hours=5)).date()), Counter())[
            label
        ] += 1
        bands["<60%" if c < 0.6 else "60–80%" if c < 0.8 else "80–100%"] += 1
    return dict(
        total=n,
        counts={k: totals[k] for k in ("POS", "NEG", "NEU")},
        average_confidence=s / n if n else None,
        needs_review=review,
        domains=domains,
        trend=[{"date": k, **v} for k, v in sorted(days.items())],
        confidence_bands=bands,
    )


@router.get("/dashboard/overview")
@router.get("/analytics")
def analytics(
    f: Filters = Depends(), a: Access = Depends(access), db: Session = Depends(database)
):
    return overview(db, a.workspace.id, f)


@router.get("/models")
@router.get("/models/metrics")
def models(a: Access = Depends(access)):
    experiments = {}
    for file in [
        "classical-benchmark",
        "release-comparison",
        "upgrade-comparison",
        "tahrirchi-benchmark",
        "mbert-benchmark",
        "xlmr-benchmark",
        "external-evaluation",
        "robustness",
    ]:
        p = ROOT / "ml/reports" / (file + ".json")
        if p.exists():
            experiments[file] = json.loads(p.read_text())
    return {"active": predictor().meta, "experiments": experiments}


@router.get("/corpus")
def corpus(a: Access = Depends(access)):
    return {
        "profile": json.loads((ROOT / "ml/reports/corpus-profile.json").read_text()),
        "release": json.loads((ROOT / "ml/reports/dataset-v001.json").read_text()),
    }


class ReportInput(BaseModel):
    title: str = Field(default="Sentiment hisoboti", min_length=1, max_length=160)
    format: Literal["csv", "xlsx", "pdf"] = "csv"
    filters: Filters = Field(default_factory=Filters)


def safe_cell(value):
    if isinstance(value, str) and (
        value.lstrip().startswith(("=", "+", "-", "@"))
        or value.startswith(("\t", "\r", "\n"))
    ):
        return "'" + value
    return value


def export_rows(db, q):
    yield [
        "qator",
        "matn",
        "sentiment",
        "ishonch",
        "holat",
        "domen",
        "model",
        "sana_utc",
        "tuzatilgan_label",
    ]
    feedback = (
        select(Feedback.label)
        .where(Feedback.prediction_id == Prediction.id)
        .order_by(Feedback.created_at.desc())
        .limit(1)
        .scalar_subquery()
    )
    stmt = (
        select(Prediction, feedback)
        .where(*q)
        .order_by(Prediction.batch_id, Prediction.row_no, Prediction.created_at)
    )
    for p, corrected in db.execute(stmt.execution_options(yield_per=500)):
        yield list(
            map(
                safe_cell,
                [
                    p.row_no,
                    p.text,
                    p.label,
                    p.confidence,
                    p.status,
                    p.domain,
                    p.model_version,
                    p.created_at.isoformat() + "Z",
                    corrected,
                ],
            )
        )


def make_pdf(title, stats, model, filters):
    out = io.BytesIO()
    c = Canvas(out, pagesize=A4)
    font = "Helvetica"
    path = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    if path.exists():
        font = "USI-Sans"
        if font not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(font, str(path)))
    c.setTitle(title)
    c.setFont(font, 11)
    c.drawString(45, 791, "Uzbek Sentiment Intelligence")
    c.setFont(font, 18)
    c.drawString(45, 742, title[:44])
    c.setFont(font, 11)
    lines = [
        f"Tahlil qilingan sharhlar: {stats['total']}",
        f"Model: {model}",
        f"Yaratilgan vaqt: {utcnow():%Y-%m-%d %H:%M} UTC",
        f"Davr: {filters.since or 'boshidan'} — {filters.until or 'bugungacha'}",
        f"Domen: {filters.domain or 'barchasi'}",
        f"Tekshiruv talab qiladigan sharhlar: {stats['needs_review']}",
        f"O‘rtacha ishonch: {stats['average_confidence'] or 0:.1%}",
    ]
    for i, line in enumerate(lines):
        c.drawString(45, 705 - i * 23, line)
    for i, (label, color) in enumerate(
        [("POS", "#159B72"), ("NEU", "#8792A5"), ("NEG", "#DC5A62")]
    ):
        y = 475 - i * 49
        n = stats["counts"][label]
        c.setFillColor("#182230")
        c.drawString(45, y, f"{label}    {n}")
        c.setFillColor(color)
        c.rect(145, y, 340 * n / max(stats["total"], 1), 10, fill=1, stroke=0)
    c.save()
    return out.getvalue()


def report_info(r):
    return dict(
        id=r.id,
        title=r.title,
        format=r.format,
        summary=r.summary,
        created_at=r.created_at,
    )


@router.post("/reports", status_code=201)
def make_report(
    data: ReportInput, a: Access = Depends(writer), db: Session = Depends(database)
):
    throttle("report:" + a.workspace.id, 30, 3600)
    q = clauses(a.workspace.id, data.filters)
    n = db.scalar(select(func.count()).select_from(Prediction).where(*q))
    if n > 50000:
        raise HTTPException(
            422, "Eksport uchun davr yoki datasetni toraytiring (50 000 qator)."
        )
    stats = overview(db, a.workspace.id, data.filters)
    if data.format == "pdf":
        raw = make_pdf(data.title, stats, predictor().meta["version"], data.filters)
    elif data.format == "csv":
        out = io.StringIO(newline="")
        csv.writer(out).writerows(export_rows(db, q))
        raw = out.getvalue().encode("utf-8-sig")
    else:
        book = Workbook(write_only=True)
        sheet = book.create_sheet("Natijalar")
        for row in export_rows(db, q):
            sheet.append(row)
        out = io.BytesIO()
        book.save(out)
        raw = out.getvalue()
    key = put(raw, "." + data.format)
    r = Report(
        workspace_id=a.workspace.id,
        title=data.title,
        format=data.format,
        storage_key=key,
        summary={
            "rows": n,
            "counts": stats["counts"],
            "filters": data.filters.model_dump(mode="json", exclude_none=True),
            "model": predictor().meta["version"],
        },
    )
    db.add(r)
    audit(db, a, "report.create")
    db.commit()
    return report_info(r)


@router.get("/reports")
def reports(a: Access = Depends(access), db: Session = Depends(database)):
    return [
        report_info(r)
        for r in db.scalars(
            select(Report)
            .where(Report.workspace_id == a.workspace.id)
            .order_by(Report.created_at.desc())
            .limit(100)
        )
    ]


@router.get("/reports/{id}/download")
def download(id: str, a: Access = Depends(access), db: Session = Depends(database)):
    r = scoped(db, Report, id, a)
    return FileResponse(
        BLOBS / r.storage_key, filename=f"sentiment-{r.id[:8]}.{r.format}"
    )


@router.post("/public/analyze")
def public_analyze(data: Input, request: Request):
    throttle("public:" + request.client.host, 30, 60)
    if not data.text.strip():
        raise HTTPException(422, "Matn kiriting.")
    return predictor().predict([data.text.strip()])[0]

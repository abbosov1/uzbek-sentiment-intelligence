from hashlib import sha256
from itertools import islice
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.app.auth import Access, access, audit, writer, throttle
from backend.app.database import Batch, Dataset, Version, database
from backend.app.jobs import enqueue
from backend.app.storage import BLOBS, LIMIT, inspect, put, read_sheet
from ml.src.inference import predictor

router = APIRouter(prefix="/api/v1")


def scoped(db, cls, id, a):
    value = db.scalar(
        select(cls).where(cls.id == id, cls.workspace_id == a.workspace.id)
    )
    if not value:
        raise HTTPException(404, "Yozuv topilmadi.")
    return value


def ver_info(v):
    return dict(
        id=v.id,
        version=v.number,
        filename=v.filename,
        columns=v.columns,
        rows=v.rows,
        sha256=v.digest,
        created_at=v.created_at,
    )


def ds_info(d, versions):
    return dict(
        id=d.id,
        name=d.name,
        domain=d.domain,
        is_demo=d.is_demo,
        created_at=d.created_at,
        versions=[ver_info(v) for v in versions],
    )


def batch_info(b):
    return {
        k: getattr(b, k)
        for k in (
            "id",
            "version_id",
            "column",
            "model_version",
            "status",
            "total",
            "done",
            "failed",
            "error",
            "created_at",
        )
    }


@router.get("/datasets")
def list_data(a: Access = Depends(access), db: Session = Depends(database)):
    data = db.scalars(
        select(Dataset)
        .where(Dataset.workspace_id == a.workspace.id)
        .order_by(Dataset.created_at.desc())
    ).all()
    versions = db.scalars(
        select(Version)
        .join(Dataset)
        .where(Dataset.workspace_id == a.workspace.id)
        .order_by(Version.number.desc())
    ).all()
    lookup = {}
    for v in versions:
        lookup.setdefault(v.dataset_id, []).append(v)
    return [ds_info(d, lookup.get(d.id, [])) for d in data]


@router.post("/datasets", status_code=201)
def upload(
    file: UploadFile = File(),
    name: str = Form("", max_length=160),
    domain: str = Form("e-commerce", max_length=80),
    dataset_id: str | None = Form(None),
    a: Access = Depends(writer),
    db: Session = Depends(database),
):
    throttle("upload:" + a.workspace.id, 50, 3600)
    filename = Path((file.filename or "").replace("\\", "/")).name[:180]
    raw = file.file.read(LIMIT + 1)
    suffix = Path(filename).suffix.lower()
    columns, n, preview = inspect(raw, suffix)
    if dataset_id:
        d = db.scalar(
            select(Dataset)
            .where(Dataset.id == dataset_id, Dataset.workspace_id == a.workspace.id)
            .with_for_update()
        )
        if not d:
            raise HTTPException(404, "Dataset topilmadi.")
    else:
        d = Dataset(
            workspace_id=a.workspace.id,
            name=name.strip() or filename,
            domain=domain.strip() or "general",
            is_demo=a.user.is_demo,
        )
        db.add(d)
        db.flush()
    seq = (
        db.scalar(select(func.max(Version.number)).where(Version.dataset_id == d.id))
        or 0
    ) + 1
    key = put(raw, suffix)
    try:
        v = Version(
            dataset_id=d.id,
            number=seq,
            filename=filename,
            digest=sha256(raw).hexdigest(),
            columns=columns,
            rows=n,
            storage_key=key,
        )
        db.add(v)
        audit(db, a, "dataset.upload", d.id)
        db.commit()
    except Exception:
        db.rollback()
        (BLOBS / key).unlink(missing_ok=True)
        raise
    return ds_info(d, [v]) | {"preview": preview}


@router.get("/datasets/{id}/preview")
def preview(
    id: str,
    version_id: str | None = None,
    a: Access = Depends(access),
    db: Session = Depends(database),
):
    d = scoped(db, Dataset, id, a)
    q = select(Version).where(Version.dataset_id == d.id)
    if version_id:
        q = q.where(Version.id == version_id)
    v = db.scalars(q.order_by(Version.number.desc())).first()
    if not v:
        raise HTTPException(404, "Versiya topilmadi.")
    with read_sheet(
        (BLOBS / v.storage_key).read_bytes(), Path(v.filename).suffix.lower()
    ) as rows:
        next(rows)
        return ver_info(v) | {"preview": list(islice(rows, 30))}


@router.delete("/datasets/{id}")
def remove(id: str, a: Access = Depends(writer), db: Session = Depends(database)):
    d = db.scalar(
        select(Dataset)
        .where(Dataset.id == id, Dataset.workspace_id == a.workspace.id)
        .with_for_update()
    )
    if not d:
        raise HTTPException(404, "Dataset topilmadi.")
    versions = db.scalars(select(Version).where(Version.dataset_id == d.id)).all()
    if db.scalar(
        select(Batch.id)
        .where(
            Batch.version_id.in_([v.id for v in versions]),
            Batch.status.in_(["QUEUED", "PROCESSING"]),
        )
        .limit(1)
    ):
        raise HTTPException(409, "Avval faol jarayonni yakunlang yoki bekor qiling.")
    db.delete(d)
    audit(db, a, "dataset.delete", id)
    db.commit()
    for v in versions:
        (BLOBS / v.storage_key).unlink(missing_ok=True)
    return {"ok": True}


class BatchInput(BaseModel):
    version_id: str
    column: str = Field(min_length=1, max_length=160)


@router.post("/batches", status_code=202)
def start(
    data: BatchInput, a: Access = Depends(writer), db: Session = Depends(database)
):
    throttle("batch:" + a.workspace.id, 60, 3600)
    v = db.scalar(
        select(Version)
        .join(Dataset)
        .where(Version.id == data.version_id, Dataset.workspace_id == a.workspace.id)
        .with_for_update(of=Dataset)
    )
    if not v:
        raise HTTPException(404, "Dataset versiyasi topilmadi.")
    if data.column not in v.columns:
        raise HTTPException(422, "Matn ustunini tanlang.")
    b = Batch(
        workspace_id=a.workspace.id,
        version_id=v.id,
        column=data.column,
        model_version=predictor().meta["version"],
        status="QUEUED",
        total=v.rows,
    )
    db.add(b)
    db.flush()
    audit(db, a, "batch.start", b.id)
    db.commit()
    enqueue(b.id)
    return batch_info(b)


@router.get("/batches")
def batches(a: Access = Depends(access), db: Session = Depends(database)):
    return [
        batch_info(b)
        for b in db.scalars(
            select(Batch)
            .where(Batch.workspace_id == a.workspace.id)
            .order_by(Batch.created_at.desc())
            .limit(100)
        )
    ]


@router.get("/batches/{id}")
def get_batch(id: str, a: Access = Depends(access), db: Session = Depends(database)):
    return batch_info(scoped(db, Batch, id, a))


@router.post("/batches/{id}/{operation}")
def change_job(
    id: str,
    operation: str,
    a: Access = Depends(writer),
    db: Session = Depends(database),
):
    b = db.scalar(
        select(Batch)
        .where(Batch.id == id, Batch.workspace_id == a.workspace.id)
        .with_for_update()
    )
    if not b:
        raise HTTPException(404, "Jarayon topilmadi.")
    if operation == "retry" and b.status in {"FAILED", "CANCELLED"}:
        b.status = "QUEUED"
        b.error = None
    elif operation == "cancel" and b.status in {"PROCESSING", "QUEUED"}:
        b.status = "CANCELLED"
    else:
        raise HTTPException(409, "Jarayon holati bu amal uchun mos emas.")
    db.commit()
    if b.status == "QUEUED":
        enqueue(b.id)
    return batch_info(b)

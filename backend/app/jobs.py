import logging
import time
from datetime import timedelta
from itertools import islice
from pathlib import Path

from redis.exceptions import RedisError
from rq import Queue, SimpleWorker
from sqlalchemy import delete, select, or_

from backend.app.auth import redis_conn
from backend.app.database import (
    Batch,
    Dataset,
    Prediction,
    Report,
    Session,
    User,
    Member,
    Version,
    Workspace,
    Login,
    utcnow,
)
from backend.app.storage import BLOBS, read_sheet
from ml.src.inference import predictor
from ml.src.text import EMAIL, PHONE

queue = Queue("usi-batches", connection=redis_conn, default_timeout=3600)


def prediction(workspace_id, text, domain, result, **fields):
    text = PHONE.sub("[telefon]", EMAIL.sub("[email]", text))
    return Prediction(
        workspace_id=workspace_id,
        text=text,
        domain=domain,
        label=result.get("label"),
        confidence=result.get("confidence"),
        result=result,
        status=result["status"],
        model_version=result["model_version"],
        **fields,
    )


def enqueue(bid):
    # The DB row is a durable outbox. A worker reconciles missed notifications.
    try:
        if redis_conn.set("usi:dispatch:" + bid, 1, ex=30, nx=True):
            queue.enqueue(
                "backend.app.jobs.run_batch", bid, result_ttl=60, failure_ttl=86400
            )
    except RedisError:
        pass


def run_batch(bid):
    lock = redis_conn.lock("usi:run:" + bid, timeout=120, blocking_timeout=0)
    if not lock.acquire(blocking=False):
        return
    try:
        with Session() as db:
            job = db.get(Batch, bid, with_for_update=True)
            if not job or job.status not in {"QUEUED", "PROCESSING"}:
                return
            model = predictor(job.model_version)
            if job.model_version != model.meta["version"]:
                raise ValueError("Model versiyasi mavjud emas.")
            ver = db.get(Version, job.version_id)
            ds = db.get(Dataset, ver.dataset_id)
            job.status = "PROCESSING"
            db.commit()
            col = ver.columns.index(job.column)
            with read_sheet(
                (BLOBS / ver.storage_key).read_bytes(),
                Path(ver.filename).suffix.lower(),
            ) as rows:
                next(rows)
                offset = job.done + job.failed
                remaining = islice(rows, offset, None)
                while chunk := list(islice(remaining, 64)):
                    db.refresh(job, with_for_update=True)
                    if job.status == "CANCELLED":
                        return
                    valid = []
                    texts = []
                    for row in chunk:
                        value = (row[col] if len(row) > col else "").strip()
                        texts.append(value)
                        if 0 < len(value) <= 5000:
                            valid.append(value)
                    results = iter(model.predict(valid)) if valid else iter(())
                    for i, text in enumerate(texts, offset + 1):
                        if 0 < len(text) <= 5000:
                            result = next(results)
                            job.done += 1
                        else:
                            result = {
                                "status": "INVALID",
                                "model_version": job.model_version,
                                "error": "Bo‘sh yoki 5 000 belgidan uzun matn.",
                            }
                            job.failed += 1
                        db.add(
                            prediction(
                                job.workspace_id,
                                text[:5000],
                                ds.domain,
                                result,
                                batch_id=bid,
                                row_no=i,
                                is_demo=ds.is_demo,
                            )
                        )
                    db.commit()
                    offset += len(chunk)
                    lock.reacquire()
                    redis_conn.set("usi:worker", str(time.time()), ex=120)
                db.refresh(job, with_for_update=True)
                if job.status != "CANCELLED":
                    job.status = "PARTIALLY_COMPLETED" if job.failed else "COMPLETED"
                    db.commit()
    except Exception:
        logging.exception("Batch %s failed", bid)
        with Session() as db:
            job = db.get(Batch, bid)
            if job and job.status != "CANCELLED":
                job.status = "FAILED"
                job.error = "Faylni qayta ishlashda xato yuz berdi."
                db.commit()
    finally:
        if lock.owned():
            lock.release()


def cleanup():
    now = utcnow()
    with Session() as db:
        active_batches = select(Batch.id).where(
            Batch.status.in_(["QUEUED", "PROCESSING"])
        )
        active_datasets = (
            select(Version.dataset_id)
            .join(Batch, Batch.version_id == Version.id)
            .where(Batch.status.in_(["QUEUED", "PROCESSING"]))
        )
        db.execute(delete(Login).where(Login.expires_at <= now))
        for w in db.scalars(select(Workspace)):
            cutoff = now - timedelta(days=w.retention_days)
            db.execute(
                delete(Prediction).where(
                    Prediction.workspace_id == w.id,
                    Prediction.created_at < cutoff,
                    or_(
                        Prediction.batch_id.is_(None),
                        Prediction.batch_id.not_in(active_batches),
                    ),
                )
            )
            db.execute(
                delete(Report).where(
                    Report.workspace_id == w.id, Report.created_at < cutoff
                )
            )
            db.execute(
                delete(Dataset).where(
                    Dataset.workspace_id == w.id,
                    Dataset.created_at < cutoff,
                    Dataset.id.not_in(active_datasets),
                )
            )
        for u in db.scalars(
            select(User).where(
                User.is_demo == True, User.created_at < now - timedelta(days=1)
            )
        ):
            for wid in db.scalars(
                select(Member.workspace_id).where(
                    Member.user_id == u.id, Member.role == "owner"
                )
            ):
                db.execute(delete(Workspace).where(Workspace.id == wid))
            db.delete(u)
        db.commit()
        keep = set(db.scalars(select(Version.storage_key))) | set(
            db.scalars(select(Report.storage_key))
        )
        for p in BLOBS.iterdir():
            if p.name not in keep and time.time() - p.stat().st_mtime > 3600:
                p.unlink(missing_ok=True)


def work():
    predictor()
    last_cleanup = 0
    while True:
        redis_conn.set("usi:worker", str(time.time()), ex=120)
        if time.monotonic() - last_cleanup > 3600 or not last_cleanup:
            cleanup()
            last_cleanup = time.monotonic()
        with Session() as db:
            ids = db.scalars(
                select(Batch.id)
                .where(Batch.status.in_(["QUEUED", "PROCESSING"]))
                .limit(100)
            )
            for bid in ids:
                enqueue(bid)
        if len(queue):
            SimpleWorker([queue], connection=redis_conn).work(
                burst=True, logging_level="WARNING"
            )
        time.sleep(1)


if __name__ == "__main__":
    work()

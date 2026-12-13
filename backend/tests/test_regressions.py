"""Regression checks for streamed upload limits, normalization and archived jobs."""

import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path

from pydantic import ValidationError
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from backend.app.request_limits import RequestLimit
from backend.app.auth import Registration, SpaceInput
from backend.app.database import (
    Base,
    Dataset,
    Version,
    Batch,
    Workspace,
    Prediction,
    utcnow,
)
from backend.app import jobs
from ml.src.inference import predictor


class RequestLimits(unittest.IsolatedAsyncioTestCase):
    async def request(self, chunks, length=None):
        sent = []
        received = []
        scope = {"type": "http", "path": "/api/v1/datasets", "headers": []}
        if length is not None:
            scope["headers"] = [(b"content-length", length)]
        messages = iter(
            [
                {"type": "http.request", "body": body, "more_body": i < len(chunks) - 1}
                for i, body in enumerate(chunks)
            ]
        )

        async def receive():
            return next(messages)

        async def send(message):
            sent.append(message)

        async def app(scope, receive, send):
            while True:
                message = await receive()
                received.append(message["body"])
                if not message.get("more_body"):
                    break

        await RequestLimit(app, maximum=8)(scope, receive, send)
        return sent, received

    async def test_chunked_body_is_bounded(self):
        sent, received = await self.request([b"12345", b"6789"])
        self.assertEqual(sent[0]["status"], 413)
        self.assertEqual(received, [])

    async def test_small_chunks_reach_parser_intact(self):
        sent, received = await self.request([b"1234", b"5678"])
        self.assertEqual(sent, [])
        self.assertEqual(b"".join(received), b"12345678")

    async def test_declared_size_is_bounded(self):
        sent, _ = await self.request([], b"9")
        self.assertEqual(sent[0]["status"], 413)


class InputsAndModels(unittest.TestCase):
    def test_blank_workspace_rejected(self):
        with self.assertRaises(ValidationError):
            SpaceInput(name="  ")
        with self.assertRaises(ValidationError):
            Registration(
                name=" ", workspace="Shop", email="a@example.com", password="testpass"
            )
        self.assertEqual(SpaceInput(name="  Shop  ").name, "Shop")

    def test_archived_model_can_finish_existing_job(self):
        self.assertEqual(predictor("usi-cpu-v001").meta["version"], "usi-cpu-v001")
        with self.assertRaises(ValueError):
            predictor("../release")

    def test_review_explains_contrast_and_mixed_script(self):
        result = predictor().predict(
            ["Sifati yaxshi lekin narxi qimmat.", "Хизмат juda yaxshi."]
        )
        self.assertIn("contrast", result[0]["review_reasons"])
        self.assertIn("mixed_script", result[1]["review_reasons"])
        self.assertEqual(result[0]["status"], "NEEDS_REVIEW")
        self.assertTrue(result[0]["review_messages"])
        self.assertIn(
            "negation",
            predictor().predict(["Taomni yoqtirmadim."])[0]["review_reasons"],
        )
        self.assertEqual(predictor().predict([]), [])

    def test_retention_preserves_active_input(self):
        from datetime import timedelta

        engine = create_engine("sqlite://")
        Base.metadata.create_all(engine)
        session = sessionmaker(engine)
        with session() as db:
            workspace = Workspace(name="Test", retention_days=1)
            db.add(workspace)
            db.flush()
            data = Dataset(
                workspace_id=workspace.id,
                name="Pending file",
                domain="general",
                created_at=utcnow() - timedelta(days=3),
            )
            db.add(data)
            db.flush()
            version = Version(
                dataset_id=data.id,
                number=1,
                filename="test.csv",
                digest="0" * 64,
                columns=["text"],
                rows=1,
                storage_key="test.csv",
            )
            db.add(version)
            db.flush()
            db.add(
                Batch(
                    workspace_id=workspace.id,
                    version_id=version.id,
                    column="text",
                    model_version="usi-cpu-v001",
                    status="QUEUED",
                    total=1,
                )
            )
            db.flush()
            batch = db.scalar(select(Batch))
            db.add(
                jobs.prediction(
                    workspace.id,
                    "Yaxshi",
                    "general",
                    {
                        "status": "PREDICTED",
                        "label": "POS",
                        "confidence": 0.9,
                        "model_version": "usi-cpu-v001",
                    },
                    batch_id=batch.id,
                    row_no=1,
                    created_at=utcnow() - timedelta(days=3),
                )
            )
            db.commit()
        with (
            TemporaryDirectory() as temp,
            patch.object(jobs, "Session", session),
            patch.object(jobs, "BLOBS", Path(temp)),
        ):
            jobs.cleanup()
            with session() as db:
                self.assertIsNotNone(db.scalar(select(Dataset)))
                self.assertIsNotNone(db.scalar(select(Prediction)))
                db.scalar(select(Batch)).status = "COMPLETED"
                db.commit()
            jobs.cleanup()
            with session() as db:
                self.assertIsNone(db.scalar(select(Dataset)))
                self.assertIsNone(db.scalar(select(Prediction)))
        engine.dispose()

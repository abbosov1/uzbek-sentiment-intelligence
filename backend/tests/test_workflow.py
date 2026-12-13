"""Live contract test. Uses two disposable accounts on the explicitly selected API."""

import csv
import io
import os
import secrets
import time
import unittest

import httpx
from openpyxl import Workbook, load_workbook


@unittest.skipUnless(
    os.environ.get("USI_TEST_URL"), "set USI_TEST_URL to a running test instance"
)
class WorkspaceFlow(unittest.TestCase):
    def setUp(self):
        self.url = os.environ["USI_TEST_URL"].rstrip("/")
        self.accounts = []
        self.addCleanup(self.cleanup_accounts)

    def account(self):
        email = f"workflow-{secrets.token_hex(8)}@example.invalid"
        password = secrets.token_urlsafe(20)
        client = httpx.Client(base_url=self.url + "/api/v1", timeout=30)
        credentials = {"email": email, "password": password}
        r = client.post(
            "/auth/register",
            json={**credentials, "name": "Test", "workspace": "Test workspace"},
        )
        self.assertEqual(r.status_code, 201)
        data = r.json()
        client.headers["x-csrf-token"] = data["csrf"]
        self.accounts.append((client, credentials))
        return client, credentials, data

    def cleanup_accounts(self):
        for client, credentials in reversed(self.accounts):
            try:
                r = client.post("/auth/login", json=credentials)
                r.raise_for_status()
                client.headers["x-csrf-token"] = r.json()["csrf"]
                client.post(
                    "/auth/delete", json={"password": credentials["password"]}
                ).raise_for_status()
            finally:
                client.close()

    def complete(self, client, job):
        for _ in range(120):
            response = client.get(f"/batches/{job}")
            response.raise_for_status()
            data = response.json()
            if data["status"] not in {"QUEUED", "PROCESSING"}:
                return data
            time.sleep(0.5)
        self.fail("Batch did not finish within 60 seconds")

    def test_customer_workflow(self):
        owner, credentials, initial = self.account()
        other, other_credentials, _ = self.account()
        self.assertEqual(owner.get("/me").json()["role"], "owner")
        self.assertEqual(
            owner.patch(
                "/workspace", json={"name": "  ", "retention_days": 90}
            ).status_code,
            422,
        )
        pred = owner.post(
            "/predictions", json={"text": "Xizmatdan umuman mamnun emasman."}
        )
        self.assertEqual(pred.status_code, 201)
        self.assertEqual(pred.json()["label"], "NEG")
        pid = pred.json()["id"]
        self.assertEqual(
            owner.get("/predictions", params={"q": "umuman mamnun"}).json()["total"], 1
        )
        self.assertEqual(
            owner.get("/predictions", params={"q": "%"}).json()["total"], 0
        )
        self.assertEqual(other.get(f"/predictions/{pid}").status_code, 404)
        self.assertEqual(
            owner.get("/analytics?since=2026-12-12&until=2026-12-10").status_code, 422
        )
        self.assertEqual(
            owner.get("/predictions", params={"label": "NEG"}).json()["total"], 1
        )
        owner.post(
            f"/predictions/{pid}/feedback", json={"label": "NEG", "note": "Tekshirildi"}
        ).raise_for_status()
        self.assertEqual(
            owner.get(f"/predictions/{pid}").json()["feedback"][0]["label"], "NEG"
        )
        upload = owner.post(
            "/datasets",
            files={
                "file": ("reviews.csv", "matn,id\nYaxshi,1\n,2\nYomon,3\n".encode())
            },
        )
        self.assertEqual(upload.status_code, 201)
        dataset = upload.json()
        did = dataset["id"]
        version = dataset["versions"][0]
        self.assertEqual(version["rows"], 3)
        self.assertEqual(other.get(f"/datasets/{did}/preview").status_code, 404)
        self.assertEqual(
            owner.get(f"/datasets/{did}/preview").json()["columns"], ["matn", "id"]
        )
        b = owner.post("/batches", json={"version_id": version["id"], "column": "matn"})
        self.assertEqual(b.status_code, 202)
        bid = b.json()["id"]
        done = self.complete(owner, bid)
        self.assertEqual(
            (done["status"], done["done"], done["failed"]),
            ("PARTIALLY_COMPLETED", 2, 1),
        )
        results = owner.get(f"/batches/{bid}/results").json()["items"]
        self.assertEqual([r["row_no"] for r in results], [1, 2, 3])
        self.assertEqual(results[1]["status"], "INVALID")
        self.assertEqual(owner.get("/analytics").json()["total"], 3)

        wb = Workbook()
        ws = wb.active
        ws.append(["matn"])
        for _ in range(2000):
            ws.append(["Xizmat sifati juda yaxshi."])
        stream = io.BytesIO()
        wb.save(stream)
        updated = owner.post(
            "/datasets",
            data={"dataset_id": did},
            files={"file": ("reviews.xlsx", stream.getvalue())},
        )
        self.assertEqual(updated.status_code, 201)
        v2 = updated.json()["versions"][0]
        self.assertEqual(v2["version"], 2)
        bid2 = owner.post(
            "/batches", json={"version_id": v2["id"], "column": "matn"}
        ).json()["id"]
        self.assertEqual(
            owner.post(f"/batches/{bid2}/cancel").json()["status"], "CANCELLED"
        )
        self.assertEqual(
            owner.post(f"/batches/{bid2}/retry").json()["status"], "QUEUED"
        )
        self.assertEqual(self.complete(owner, bid2)["done"], 2000)

        for fmt in ("csv", "xlsx", "pdf"):
            report = owner.post(
                "/reports", json={"format": fmt, "filters": {"batch_id": bid}}
            )
            self.assertEqual(report.status_code, 201)
            path = f"/reports/{report.json()['id']}/download"
            self.assertEqual(other.get(path).status_code, 404)
            downloaded = owner.get(path)
            downloaded.raise_for_status()
            if fmt == "csv":
                self.assertEqual(
                    len(
                        list(
                            csv.reader(
                                io.StringIO(downloaded.content.decode("utf-8-sig"))
                            )
                        )
                    ),
                    4,
                )
            elif fmt == "xlsx":
                self.assertEqual(
                    len(
                        list(
                            load_workbook(
                                io.BytesIO(downloaded.content), read_only=True
                            ).active.values
                        )
                    ),
                    4,
                )
            else:
                self.assertTrue(downloaded.content.startswith(b"%PDF-"))

        owner.post(
            "/members", json={"email": other_credentials["email"], "role": "viewer"}
        ).raise_for_status()
        other.post(
            f"/workspaces/{initial['workspace']['id']}/activate"
        ).raise_for_status()
        self.assertEqual(other.get("/me").json()["role"], "viewer")
        self.assertEqual(
            other.post("/predictions", json={"text": "Yaxshi"}).status_code, 403
        )
        self.assertEqual(other.get(f"/predictions/{pid}").status_code, 200)
        owner.post(
            "/members", json={"email": other_credentials["email"], "role": "analyst"}
        ).raise_for_status()
        self.assertEqual(
            other.post("/predictions", json={"text": "Yaxshi"}).status_code, 201
        )
        self.assertEqual(
            other.patch(
                "/workspace", json={"name": "Test", "retention_days": 2}
            ).status_code,
            403,
        )
        owner.delete(f"/datasets/{did}").raise_for_status()
        self.assertEqual(owner.get(f"/datasets/{did}/preview").status_code, 404)
        self.assertEqual(
            owner.get("/models").json()["active"]["version"],
            pred.json()["model_version"],
        )
        password = secrets.token_urlsafe(20)
        owner.post(
            "/auth/reset",
            json={
                "email": credentials["email"],
                "password": password,
                "recovery_code": initial["recovery_code"],
            },
        ).raise_for_status()
        credentials["password"] = password
        self.assertEqual(owner.get("/me").status_code, 401)


if __name__ == "__main__":
    unittest.main()

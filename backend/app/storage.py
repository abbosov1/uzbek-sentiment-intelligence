import csv
import io
import tempfile
import zipfile
from contextlib import contextmanager
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException
from openpyxl import load_workbook

from backend.app.database import STATE

LIMIT = 10 * 1024 * 1024
MAX_ROWS = 50000
BLOBS = STATE / "objects"
BLOBS.mkdir(parents=True, exist_ok=True)


def put(data, suffix):
    key = uuid4().hex + suffix
    with tempfile.NamedTemporaryFile(dir=BLOBS, delete=False) as f:
        f.write(data)
        path = Path(f.name)
    path.replace(BLOBS / key)
    return key


def cells(row):
    return [str(v) if v is not None else "" for v in row]


@contextmanager
def read_sheet(data, suffix):
    if suffix == ".csv":
        try:
            text = data.decode("utf-8-sig")
        except UnicodeError:
            raise ValueError("CSV UTF-8 formatida bo‘lishi kerak.")
        if "\0" in text:
            raise ValueError("CSV formati noto‘g‘ri.")
        try:
            dialect = csv.Sniffer().sniff(text[:4096], delimiters=",;\t")
        except csv.Error:
            dialect = csv.excel
        yield csv.reader(io.StringIO(text, newline=""), dialect, strict=True)
    elif suffix == ".xlsx":
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            if (
                len(archive.infolist()) > 1500
                or sum(e.file_size for e in archive.infolist()) > 80 * 1024**2
            ):
                raise ValueError("XLSX ochilgandagi hajmi katta.")
            if "xl/workbook.xml" not in archive.namelist():
                raise ValueError("XLSX tarkibi noto‘g‘ri.")
        book = load_workbook(
            io.BytesIO(data), read_only=True, data_only=True, keep_links=False
        )
        try:
            sheet = book.worksheets[0]
            if (sheet.max_row or 0) > MAX_ROWS + 1 or (sheet.max_column or 0) > 80:
                raise ValueError("Jadval chegaradan katta.")
            yield (cells(row) for row in sheet.values)
        finally:
            book.close()
    else:
        raise ValueError("CSV yoki XLSX tanlang.")


def inspect(data, suffix):
    if not data or len(data) > LIMIT:
        raise HTTPException(413, "Fayl hajmi 1 baytdan 10 MB gacha bo‘lishi kerak.")
    try:
        with read_sheet(data, suffix) as rows:
            header = [v.strip() for v in next(rows, [])]
            if (
                not 1 <= len(header) <= 80
                or any(not v or len(v) > 160 for v in header)
                or len(set(header)) != len(header)
            ):
                raise ValueError(
                    "Birinchi qatorda takrorlanmagan ustun nomlari bo‘lishi kerak."
                )
            n = 0
            preview = []
            for n, row in enumerate(rows, 1):
                if n > MAX_ROWS:
                    raise ValueError("50 000 qator chegarasidan oshildi.")
                if len(row) > len(header):
                    raise ValueError(f"{n}-qatorda ustunlar soni ortiqcha.")
                if n <= 20:
                    preview.append(row + [""] * (len(header) - len(row)))
            if n == 0:
                raise ValueError("Faylda tahlil qilinadigan qator yo‘q.")
        return header, n, preview
    except HTTPException:
        raise
    except Exception as e:
        msg = str(e) if isinstance(e, ValueError) else "Fayl tarkibini o‘qib bo‘lmadi."
        raise HTTPException(422, msg[:200]) from e

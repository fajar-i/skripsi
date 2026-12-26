"""Tests for Stasiun Praktik per-session materials CRUD, auth, validation & modul_ajar injection."""

import base64
import os
import sys
import uuid
from pathlib import Path

import pytest
from fastapi import HTTPException
from httpx import ASGITransport, AsyncClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.app import auth
from backend.app.db.database import AsyncSessionLocal, init_db
from backend.app.db.models import QuizSession, SessionMaterial, Student
from backend.app.db.seeder import seed_database
from backend.app.main import app
from backend.app.routers import session_materials as sm

TEACHER_PW = "guru-praktik-test-123"


@pytest.fixture(autouse=True)
async def setup(monkeypatch, tmp_path):
    monkeypatch.setenv("LOGITRACE_TEACHER_PASSWORD", TEACHER_PW)
    monkeypatch.setenv("LOGITRACE_SECRET_KEY", "test-secret-praktik")
    monkeypatch.setenv("LOGITRACE_UPLOAD_DIR", str(tmp_path / "uploads"))
    app.dependency_overrides.clear()
    auth.reset_rate_limits()
    await init_db()
    async with AsyncSessionLocal() as db:
        await seed_database(db)
    yield
    auth.reset_rate_limits()


def client() -> AsyncClient:
    return AsyncClient(transport=ASGITransport(app=app), base_url="http://test")


async def make_session(session_number: int = 3):
    tag = uuid.uuid4().hex[:6]
    rombel = f"PRK_{tag}"
    code = f"pstd_{tag}"
    pin = "4321"
    async with AsyncSessionLocal() as db:
        student = Student(
            anonymous_code=code,
            class_rombel=rombel,
            pin_hash=auth.hash_pin(pin),
        )
        ses = QuizSession(
            class_rombel=rombel,
            title=f"Pertemuan {session_number} {tag}",
            session_number=session_number,
            is_active=True,
            join_code="ABCD",
        )
        db.add_all([student, ses])
        await db.commit()
        return ses.id, code, pin


async def login_teacher(c: AsyncClient):
    res = await c.post("/api/auth/teacher/login", json={"password": TEACHER_PW})
    assert res.status_code == 200


async def login_student(c: AsyncClient, code: str, pin: str):
    res = await c.post("/api/auth/student/login", json={
        "student_code": code,
        "pin": pin,
        "class_code": "ABCD",
    })
    assert res.status_code == 200


@pytest.mark.anyio
async def test_unauthenticated_rejected():
    sid, _, _ = await make_session(1)
    async with client() as c:
        assert (await c.get(f"/api/sessions/{sid}/materials")).status_code == 401
        assert (await c.post(f"/api/sessions/{sid}/materials", json={
            "kind": "link", "title": "Docs", "url": "https://example.com"
        })).status_code == 401
        assert (await c.post(f"/api/sessions/{sid}/materials/inject-modul-ajar")).status_code == 401


@pytest.mark.anyio
async def test_crud_upload_download_and_student_readonly(tmp_path):
    sid, code, pin = await make_session(2)
    sample_bytes = b"PK\x03\x04dummy-lkpd-content"
    sample_b64 = base64.b64encode(sample_bytes).decode()
    replacement_bytes = b"replacement-pdf-data"
    replacement_b64 = base64.b64encode(replacement_bytes).decode()

    async with client() as tc:
        await login_teacher(tc)

        # Create file attachment
        create_res = await tc.post(f"/api/sessions/{sid}/materials", json={
            "kind": "lkpd",
            "title": "LKPD Uji 2",
            "description": "Langkah praktik DHCP",
            "file_name": "lkpd_uji_2.docx",
            "file_content_base64": sample_b64,
        })
        assert create_res.status_code == 201, create_res.text
        created = create_res.json()
        mid = created["id"]
        assert created["has_file"] is True
        assert created["download_url"] == f"/api/sessions/{sid}/materials/{mid}/download"

        # Create link attachment
        link_res = await tc.post(f"/api/sessions/{sid}/materials", json={
            "kind": "link",
            "title": "Referensi SIP RFC",
            "url": "https://datatracker.ietf.org/doc/html/rfc3261",
        })
        assert link_res.status_code == 201
        link_item = link_res.json()
        assert link_item["has_file"] is False

        # Verify stored file exists on disk
        upload_dir = tmp_path / "uploads"
        files_before = list(upload_dir.iterdir())
        assert len(files_before) == 1

        # List ordered: lkpd before link
        list_res = await tc.get(f"/api/sessions/{sid}/materials")
        assert list_res.status_code == 200
        listing = list_res.json()
        assert listing["count"] == 2
        assert [m["kind"] for m in listing["materials"]] == ["lkpd", "link"]

        # Download bytes match exactly
        dl_res = await tc.get(created["download_url"])
        assert dl_res.status_code == 200
        assert dl_res.content == sample_bytes
        assert "attachment" in dl_res.headers.get("content-disposition", "").lower()

        # Student can read & download, but cannot mutate
        async with client() as sc:
            await login_student(sc, code, pin)
            assert (await sc.get(f"/api/sessions/{sid}/materials")).status_code == 200
            sdl = await sc.get(created["download_url"])
            assert sdl.status_code == 200
            assert sdl.content == sample_bytes
            assert (await sc.post(f"/api/sessions/{sid}/materials", json={
                "kind": "link", "title": "Hack", "url": "https://evil.example"
            })).status_code == 401
            assert (await sc.patch(f"/api/sessions/{sid}/materials/{mid}", json={"title": "X"})).status_code == 401
            assert (await sc.delete(f"/api/sessions/{sid}/materials/{mid}")).status_code == 401

        # Patch replaces file & deletes old blob
        patch_res = await tc.patch(f"/api/sessions/{sid}/materials/{mid}", json={
            "kind": "ppt",
            "title": "Slide Uji 2 (Revisi)",
            "file_name": "slide_revisi.pdf",
            "file_content_base64": replacement_b64,
        })
        assert patch_res.status_code == 200
        patched = patch_res.json()
        assert patched["kind"] == "ppt"
        assert patched["original_filename"] == "slide_revisi.pdf"
        files_after_replace = list(upload_dir.iterdir())
        assert len(files_after_replace) == 1
        assert files_after_replace[0].read_bytes() == replacement_bytes

        # Delete removes DB row and stored blob
        del_res = await tc.delete(f"/api/sessions/{sid}/materials/{mid}")
        assert del_res.status_code == 200
        assert list(upload_dir.iterdir()) == []
        async with AsyncSessionLocal() as db:
            assert await db.get(SessionMaterial, mid) is None


@pytest.mark.anyio
async def test_validation_guards():
    sid, _, _ = await make_session(1)
    async with client() as c:
        await login_teacher(c)

        # Bad extension
        r1 = await c.post(f"/api/sessions/{sid}/materials", json={
            "kind": "lkpd", "title": "Bad", "file_name": "evil.html",
            "file_content_base64": base64.b64encode(b"<script>1</script>").decode(),
        })
        assert r1.status_code == 400

        # Bad URL schemes
        for bad_url in ("javascript:alert(1)", "//evil.example/a", "data:text/html,hi"):
            r = await c.post(f"/api/sessions/{sid}/materials", json={
                "kind": "link", "title": "Bad URL", "url": bad_url,
            })
            assert r.status_code == 400

        # Neither file nor URL
        r2 = await c.post(f"/api/sessions/{sid}/materials", json={"kind": "lkpd", "title": "Kosong"})
        assert r2.status_code == 400

        # Invalid base64
        r3 = await c.post(f"/api/sessions/{sid}/materials", json={
            "kind": "lkpd", "title": "Bad b64", "file_name": "a.pdf",
            "file_content_base64": "%%%NOT_BASE64%%%",
        })
        assert r3.status_code == 400

        # Path traversal guard
        with pytest.raises(HTTPException):
            sm._safe_file_path(sm.get_upload_dir(), "../secret.txt")
        with pytest.raises(HTTPException):
            sm._safe_file_path(sm.get_upload_dir(), "/etc/passwd")


@pytest.mark.anyio
async def test_inject_modul_ajar_idempotent_and_strict_allowlist(monkeypatch, tmp_path):
    fake_modul = tmp_path / "modul_ajar"
    (fake_modul / "perangkat_siswa").mkdir(parents=True)
    (fake_modul / "media_ajar").mkdir(parents=True)
    (fake_modul / "rujukan").mkdir(parents=True)

    (fake_modul / "perangkat_siswa" / "03_LKPD_3_Asterisk_DialPlan_dan_Registrasi_Klien.docx").write_bytes(b"lkpd3")
    (fake_modul / "media_ajar" / "Media_Ajar_P3_Asterisk_DialPlan_Registrasi.pptx").write_bytes(b"ppt3")
    (fake_modul / "perangkat_siswa" / "00_Bahan_Ajar_Ringkas_VoIP.docx").write_bytes(b"bahan")
    (fake_modul / "rujukan" / "third_party_secret.pdf").write_bytes(b"do-not-copy")

    monkeypatch.setenv("LOGITRACE_MODUL_AJAR_DIR", str(fake_modul))

    sid3, _, _ = await make_session(3)
    sid9, _, _ = await make_session(9)

    async with client() as c:
        await login_teacher(c)

        # First inject adds all 3 allowed files (never rujukan/)
        r1 = await c.post(f"/api/sessions/{sid3}/materials/inject-modul-ajar")
        assert r1.status_code == 200, r1.text
        d1 = r1.json()
        assert d1["added"] == 3
        assert d1["skipped"] == 0

        list_res = await c.get(f"/api/sessions/{sid3}/materials")
        names = [m["original_filename"] for m in list_res.json()["materials"]]
        assert "third_party_secret.pdf" not in names
        assert set(m["source_tag"] for m in list_res.json()["materials"]) == {"injected"}

        # Second inject is idempotent
        r2 = await c.post(f"/api/sessions/{sid3}/materials/inject-modul-ajar")
        assert r2.status_code == 200
        d2 = r2.json()
        assert d2["added"] == 0
        assert d2["skipped"] == 3

        # Unsupported meeting number
        r3 = await c.post(f"/api/sessions/{sid9}/materials/inject-modul-ajar")
        assert r3.status_code == 400

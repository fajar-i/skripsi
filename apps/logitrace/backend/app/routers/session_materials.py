"""
LogiTrace: Per-session Stasiun Praktik Materials & Attachments Router.
Supports manual upload (JSON base64 — zero multipart dependency for offline labs),
external/local links, editing, deletion, safe download, and idempotent import from
the repository's own-authored `modul_ajar/` folder (strict allowlist; never rujukan/private).
"""

import base64
import binascii
import mimetypes
import os
import re
import shutil
import uuid
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from urllib.parse import urlparse

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..auth import Principal, require_teacher, require_teacher_or_student
from ..db.database import get_db
from ..db.models import QuizSession, SessionMaterial

router = APIRouter(prefix="/api/sessions", tags=["Stasiun Praktik Materials"])

ALLOWED_KINDS = ("lkpd", "ppt", "bahan", "pendukung", "link")
KIND_ORDER: Dict[str, int] = {"lkpd": 0, "ppt": 1, "bahan": 2, "pendukung": 3, "link": 4}

ALLOWED_EXTENSIONS = {
    ".pdf", ".ppt", ".pptx", ".doc", ".docx", ".xls", ".xlsx",
    ".md", ".txt", ".png", ".jpg", ".jpeg", ".webp", ".zip", ".pkt",
}
MAX_FILE_BYTES = 15 * 1024 * 1024  # 15 MB

DEFAULT_UPLOAD_DIR = Path(__file__).resolve().parents[3] / "uploads" / "praktik"
DEFAULT_MODUL_AJAR_DIR = Path(__file__).resolve().parents[5] / "modul_ajar"


@dataclass(frozen=True)
class PresetMaterial:
    rel_path: str
    kind: str
    title: str
    description: str


# Strict allowlist of own-authored curriculum files in `modul_ajar/`.
# NEVER glob or include `rujukan/`, `private/`, or third-party jobsheets.
MODUL_AJAR_PRESETS: Dict[int, Tuple[PresetMaterial, ...]] = {
    1: (
        PresetMaterial(
            "perangkat_siswa/01_LKPD_1_Simulasi_Telepon_IP_Packet_Tracer.docx",
            "lkpd",
            "LKPD 1: Simulasi Telepon IP (Packet Tracer)",
            "Lembar kerja praktik stasiun 1 — simulasi IP Phone pada Cisco Packet Tracer.",
        ),
        PresetMaterial(
            "media_ajar/Media_Ajar_P1_Konsep_dan_Simulasi_VoIP.pptx",
            "ppt",
            "Slide P1: Konsep & Simulasi VoIP",
            "Media tayang pertemuan 1 tentang arsitektur dan konsep dasar VoIP.",
        ),
        PresetMaterial(
            "perangkat_siswa/00_Bahan_Ajar_Ringkas_VoIP.docx",
            "bahan",
            "Bahan Ajar Ringkas VoIP",
            "Ringkasan konsep, protokol, dan istilah penting layanan VoIP.",
        ),
        PresetMaterial(
            "perangkat_siswa/06_Slip_Bantuan_Siswa.docx",
            "pendukung",
            "Slip Bantuan Siswa",
            "Kartu bantu singkat saat siswa membutuhkan panduan di stasiun praktik.",
        ),
        PresetMaterial(
            "Modul_Ajar_VoIP_TP2.3_v2.docx",
            "pendukung",
            "Modul Ajar VoIP TP 2.3 (Referensi Guru)",
            "Dokumen modul ajar lengkap sebagai pegangan pelaksanaan pembelajaran.",
        ),
    ),
    2: (
        PresetMaterial(
            "perangkat_siswa/02_LKPD_2_Server_Softswitch_DHCP_Debian9.docx",
            "lkpd",
            "LKPD 2: Server Softswitch & DHCP (Debian 9)",
            "Lembar kerja praktik stasiun 2 — instalasi server softswitch dan layanan DHCP.",
        ),
        PresetMaterial(
            "media_ajar/Media_Ajar_P2_Server_Softswitch_DHCP.pptx",
            "ppt",
            "Slide P2: Server Softswitch & DHCP",
            "Media tayang pertemuan 2 tentang server softswitch dan pengalamatan DHCP.",
        ),
        PresetMaterial(
            "perangkat_siswa/00_Bahan_Ajar_Ringkas_VoIP.docx",
            "bahan",
            "Bahan Ajar Ringkas VoIP",
            "Ringkasan konsep, protokol, dan istilah penting layanan VoIP.",
        ),
    ),
    3: (
        PresetMaterial(
            "perangkat_siswa/03_LKPD_3_Asterisk_DialPlan_dan_Registrasi_Klien.docx",
            "lkpd",
            "LKPD 3: Asterisk, Dial Plan & Registrasi Klien",
            "Lembar kerja praktik stasiun 3 — konfigurasi Asterisk, dial plan, dan ekstensi.",
        ),
        PresetMaterial(
            "media_ajar/Media_Ajar_P3_Asterisk_DialPlan_Registrasi.pptx",
            "ppt",
            "Slide P3: Asterisk, Dial Plan & Registrasi",
            "Media tayang pertemuan 3 tentang konfigurasi ekstensi dan dial plan Asterisk.",
        ),
        PresetMaterial(
            "perangkat_siswa/00_Bahan_Ajar_Ringkas_VoIP.docx",
            "bahan",
            "Bahan Ajar Ringkas VoIP",
            "Ringkasan konsep, protokol, dan istilah penting layanan VoIP.",
        ),
    ),
    4: (
        PresetMaterial(
            "perangkat_siswa/04_LKPD_4_Troubleshooting_Layanan_VoIP.docx",
            "lkpd",
            "LKPD 4: Troubleshooting Layanan VoIP",
            "Lembar kerja praktik stasiun 4 — diagnosis dan perbaikan gangguan layanan VoIP.",
        ),
        PresetMaterial(
            "media_ajar/Media_Ajar_P4_Troubleshooting_VoIP.pptx",
            "ppt",
            "Slide P4: Troubleshooting VoIP",
            "Media tayang pertemuan 4 tentang alur diagnosis gangguan panggilan VoIP.",
        ),
        PresetMaterial(
            "perangkat_siswa/00_Bahan_Ajar_Ringkas_VoIP.docx",
            "bahan",
            "Bahan Ajar Ringkas VoIP",
            "Ringkasan konsep, protokol, dan istilah penting layanan VoIP.",
        ),
        PresetMaterial(
            "perangkat_siswa/05_Kartu_Gejala_Cek_VoIP.docx",
            "pendukung",
            "Kartu Gejala & Cek VoIP",
            "Kartu bantu diagnosis cepat untuk kegiatan troubleshooting pertemuan 4.",
        ),
    ),
}


def get_upload_dir() -> Path:
    env_dir = os.getenv("LOGITRACE_UPLOAD_DIR")
    path = Path(env_dir).resolve() if env_dir else DEFAULT_UPLOAD_DIR
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_modul_ajar_dir() -> Path:
    env_dir = os.getenv("LOGITRACE_MODUL_AJAR_DIR")
    return Path(env_dir).resolve() if env_dir else DEFAULT_MODUL_AJAR_DIR


def sanitize_display_filename(raw_name: str) -> str:
    base = Path(str(raw_name or "").replace("\\", "/")).name.strip()
    cleaned = re.sub(r'[\x00-\x1f"<>|:*?]+', "_", base)
    return cleaned[:200] if cleaned else "lampiran"


def validate_kind(kind: str) -> str:
    norm = (kind or "").strip().lower()
    if norm not in ALLOWED_KINDS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Jenis lampiran tidak valid. Pilih salah satu: {', '.join(ALLOWED_KINDS)}.",
        )
    return norm


def validate_url(raw_url: Optional[str]) -> Optional[str]:
    if raw_url is None:
        return None
    url = raw_url.strip()
    if not url:
        return None
    if url.startswith("/") and not url.startswith("//"):
        return url
    parsed = urlparse(url)
    if parsed.scheme in ("http", "https") and parsed.netloc:
        return url
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Tautan harus diawali http://, https://, atau path lokal /...",
    )


def validate_extension(filename: str) -> str:
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        allowed_txt = ", ".join(sorted(ALLOWED_EXTENSIONS))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Format berkas '{ext or '(tanpa ekstensi)'}' tidak didukung. Diizinkan: {allowed_txt}.",
        )
    return ext


def decode_base64_file(raw_b64: str) -> bytes:
    payload = raw_b64.strip()
    if payload.startswith("data:") and "," in payload:
        payload = payload.split(",", 1)[1].strip()
    if not payload:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Isi berkas kosong.")
    # Quick upper-bound check before allocating full decoded buffer
    if len(payload) > ((MAX_FILE_BYTES * 4) // 3) + 128:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="Ukuran berkas melebihi batas 15 MB.",
        )
    try:
        data = base64.b64decode(payload, validate=True)
    except (binascii.Error, ValueError):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Encoding base64 berkas tidak valid.")
    if len(data) == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Isi berkas kosong.")
    if len(data) > MAX_FILE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="Ukuran berkas melebihi batas 15 MB.",
        )
    return data


def _safe_file_path(upload_dir: Path, stored_filename: str) -> Path:
    if not stored_filename or Path(stored_filename).name != stored_filename:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Nama berkas internal tidak valid.")
    resolved = (upload_dir / stored_filename).resolve()
    root = upload_dir.resolve()
    if root not in resolved.parents:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Akses berkas ditolak.")
    return resolved


def _remove_stored_file(stored_filename: Optional[str]) -> None:
    if not stored_filename:
        return
    try:
        path = _safe_file_path(get_upload_dir(), stored_filename)
        if path.is_file():
            path.unlink()
    except (HTTPException, OSError):
        pass


def _serialize_material(m: SessionMaterial) -> dict:
    has_file = bool(m.stored_filename)
    return {
        "id": m.id,
        "session_id": m.session_id,
        "kind": m.kind,
        "title": m.title,
        "description": m.description or "",
        "url": m.url,
        "original_filename": m.original_filename,
        "mime_type": m.mime_type,
        "file_size": m.file_size,
        "source_tag": m.source_tag,
        "has_file": has_file,
        "download_url": f"/api/sessions/{m.session_id}/materials/{m.id}/download" if has_file else None,
        "created_at": m.created_at.isoformat() if m.created_at else None,
    }


def _write_bytes_to_upload_dir(data: bytes, ext: str) -> Tuple[str, Path]:
    stored_name = f"{uuid.uuid4().hex}{ext}"
    target = _safe_file_path(get_upload_dir(), stored_name)
    target.write_bytes(data)
    return stored_name, target


async def _get_session_or_404(db: AsyncSession, session_id: str) -> QuizSession:
    ses = await db.get(QuizSession, session_id)
    if not ses:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Sesi '{session_id}' tidak ditemukan.")
    return ses


async def _get_material_or_404(db: AsyncSession, session_id: str, material_id: str) -> SessionMaterial:
    mat = await db.get(SessionMaterial, material_id)
    if not mat or mat.session_id != session_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lampiran tidak ditemukan.")
    return mat


def _count_available_presets(session_number: int) -> int:
    presets = MODUL_AJAR_PRESETS.get(int(session_number), ())
    if not presets:
        return 0
    base_dir = get_modul_ajar_dir()
    if not base_dir.is_dir():
        return 0
    count = 0
    for preset in presets:
        candidate = (base_dir / preset.rel_path).resolve()
        if base_dir.resolve() in candidate.parents and candidate.is_file():
            count += 1
    return count


class MaterialCreateRequest(BaseModel):
    kind: str = Field(default="lkpd")
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(default=None, max_length=2000)
    url: Optional[str] = Field(default=None, max_length=2000)
    file_name: Optional[str] = Field(default=None, max_length=255)
    file_content_base64: Optional[str] = None
    mime_type: Optional[str] = Field(default=None, max_length=128)


class MaterialUpdateRequest(BaseModel):
    kind: Optional[str] = None
    title: Optional[str] = Field(default=None, min_length=1, max_length=255)
    description: Optional[str] = Field(default=None, max_length=2000)
    url: Optional[str] = Field(default=None, max_length=2000)
    file_name: Optional[str] = Field(default=None, max_length=255)
    file_content_base64: Optional[str] = None
    mime_type: Optional[str] = Field(default=None, max_length=128)
    remove_file: Optional[bool] = False


@router.get("/{session_id}/materials")
async def list_session_materials(
    session_id: str,
    db: AsyncSession = Depends(get_db),
    _: Principal = Depends(require_teacher_or_student),
):
    ses = await _get_session_or_404(db, session_id)
    res = await db.execute(
        select(SessionMaterial)
        .where(SessionMaterial.session_id == session_id)
        .order_by(SessionMaterial.created_at)
    )
    rows = res.scalars().all()
    ordered = sorted(rows, key=lambda m: (KIND_ORDER.get(m.kind, 99), m.created_at or datetime.min))
    preset_count = _count_available_presets(ses.session_number)
    return {
        "session_id": ses.id,
        "session_number": ses.session_number,
        "count": len(ordered),
        "modul_ajar_available": preset_count > 0,
        "preset_count": preset_count,
        "materials": [_serialize_material(m) for m in ordered],
    }


@router.post("/{session_id}/materials", status_code=status.HTTP_201_CREATED)
async def create_session_material(
    session_id: str,
    req: MaterialCreateRequest,
    db: AsyncSession = Depends(get_db),
    _: Principal = Depends(require_teacher),
):
    await _get_session_or_404(db, session_id)
    kind = validate_kind(req.kind)
    title = req.title.strip()
    if not title:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Judul lampiran wajib diisi.")
    url = validate_url(req.url)

    original_filename = None
    stored_filename = None
    mime_type = None
    file_size = None

    if req.file_content_base64:
        if not req.file_name:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Nama berkas wajib disertakan.")
        original_filename = sanitize_display_filename(req.file_name)
        ext = validate_extension(original_filename)
        data = decode_base64_file(req.file_content_base64)
        stored_filename, _ = _write_bytes_to_upload_dir(data, ext)
        mime_type = (req.mime_type or "").strip() or mimetypes.guess_type(original_filename)[0] or "application/octet-stream"
        file_size = len(data)
    elif not url:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unggah sebuah berkas atau isi tautan URL.",
        )

    material = SessionMaterial(
        session_id=session_id,
        kind=kind,
        title=title,
        description=(req.description or "").strip() or None,
        url=url,
        original_filename=original_filename,
        stored_filename=stored_filename,
        mime_type=mime_type,
        file_size=file_size,
        source_tag="manual",
    )
    db.add(material)
    await db.commit()
    await db.refresh(material)
    return _serialize_material(material)


@router.patch("/{session_id}/materials/{material_id}")
async def update_session_material(
    session_id: str,
    material_id: str,
    req: MaterialUpdateRequest,
    db: AsyncSession = Depends(get_db),
    _: Principal = Depends(require_teacher),
):
    material = await _get_material_or_404(db, session_id, material_id)
    old_stored_to_remove: Optional[str] = None

    if req.kind is not None:
        material.kind = validate_kind(req.kind)
    if req.title is not None:
        title = req.title.strip()
        if not title:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Judul lampiran tidak boleh kosong.")
        material.title = title
    if req.description is not None:
        material.description = req.description.strip() or None
    if req.url is not None:
        material.url = validate_url(req.url)

    if req.file_content_base64:
        if not req.file_name:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Nama berkas wajib disertakan.")
        clean_name = sanitize_display_filename(req.file_name)
        ext = validate_extension(clean_name)
        data = decode_base64_file(req.file_content_base64)
        new_stored, _ = _write_bytes_to_upload_dir(data, ext)
        old_stored_to_remove = material.stored_filename
        material.original_filename = clean_name
        material.stored_filename = new_stored
        material.mime_type = (req.mime_type or "").strip() or mimetypes.guess_type(clean_name)[0] or "application/octet-stream"
        material.file_size = len(data)
        material.source_tag = "manual"
    elif req.remove_file:
        old_stored_to_remove = material.stored_filename
        material.original_filename = None
        material.stored_filename = None
        material.mime_type = None
        material.file_size = None

    if not material.stored_filename and not material.url:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Lampiran harus memiliki berkas atau tautan URL.",
        )

    await db.commit()
    await db.refresh(material)
    if old_stored_to_remove:
        _remove_stored_file(old_stored_to_remove)
    return _serialize_material(material)


@router.delete("/{session_id}/materials/{material_id}")
async def delete_session_material(
    session_id: str,
    material_id: str,
    db: AsyncSession = Depends(get_db),
    _: Principal = Depends(require_teacher),
):
    material = await _get_material_or_404(db, session_id, material_id)
    stored_to_remove = material.stored_filename
    await db.delete(material)
    await db.commit()
    if stored_to_remove:
        _remove_stored_file(stored_to_remove)
    return {"status": "deleted", "id": material_id}


@router.get("/{session_id}/materials/{material_id}/download")
async def download_session_material(
    session_id: str,
    material_id: str,
    db: AsyncSession = Depends(get_db),
    _: Principal = Depends(require_teacher_or_student),
):
    material = await _get_material_or_404(db, session_id, material_id)
    if not material.stored_filename:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lampiran ini berupa tautan tanpa berkas.")
    path = _safe_file_path(get_upload_dir(), material.stored_filename)
    if not path.is_file():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Berkas lampiran tidak ditemukan di server.")
    safe_name = sanitize_display_filename(material.original_filename or path.name)
    media_type = material.mime_type or mimetypes.guess_type(safe_name)[0] or "application/octet-stream"
    return FileResponse(path=str(path), filename=safe_name, media_type=media_type)


async def inject_modul_ajar_for_session(
    db: AsyncSession,
    ses: QuizSession,
    dry_run: bool = False,
) -> dict:
    """Idempotently copies own-authored `modul_ajar/` files matching `ses.session_number` into uploads."""
    presets = MODUL_AJAR_PRESETS.get(int(ses.session_number), ())
    if not presets:
        return {
            "session_id": ses.id,
            "session_number": ses.session_number,
            "added": 0,
            "skipped": 0,
            "missing": 0,
            "items": [],
            "message": f"Tidak ada preset Modul Ajar untuk Sesi {ses.session_number} (tersedia: Sesi 1–4).",
        }

    base_dir = get_modul_ajar_dir()
    if not base_dir.is_dir():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Folder modul_ajar tidak ditemukan di server.",
        )
    base_resolved = base_dir.resolve()

    existing_res = await db.execute(
        select(SessionMaterial.original_filename).where(SessionMaterial.session_id == ses.id)
    )
    existing_names = {row[0] for row in existing_res.all() if row[0]}

    added = 0
    skipped = 0
    missing = 0
    details: List[dict] = []
    upload_dir = get_upload_dir() if not dry_run else None

    for preset in presets:
        src = (base_dir / preset.rel_path).resolve()
        if base_resolved not in src.parents or not src.is_file():
            missing += 1
            details.append({"file": Path(preset.rel_path).name, "status": "missing"})
            continue

        orig_name = sanitize_display_filename(src.name)
        if orig_name in existing_names:
            skipped += 1
            details.append({"file": orig_name, "status": "skipped"})
            continue

        if dry_run:
            added += 1
            details.append({"file": orig_name, "kind": preset.kind, "title": preset.title, "status": "would_add"})
            continue

        ext = validate_extension(orig_name)
        stored_name = f"{uuid.uuid4().hex}{ext}"
        dst = _safe_file_path(upload_dir, stored_name)
        shutil.copy2(str(src), str(dst))
        size = dst.stat().st_size
        mime = mimetypes.guess_type(orig_name)[0] or "application/octet-stream"

        db.add(SessionMaterial(
            session_id=ses.id,
            kind=preset.kind,
            title=preset.title,
            description=preset.description,
            original_filename=orig_name,
            stored_filename=stored_name,
            mime_type=mime,
            file_size=size,
            source_tag="injected",
        ))
        existing_names.add(orig_name)
        added += 1
        details.append({"file": orig_name, "kind": preset.kind, "title": preset.title, "status": "added"})

    if not dry_run and added > 0:
        await db.commit()

    return {
        "session_id": ses.id,
        "session_number": ses.session_number,
        "added": added,
        "skipped": skipped,
        "missing": missing,
        "items": details,
        "message": (
            f"{added} berkas diimpor, {skipped} sudah ada."
            if not dry_run
            else f"[Dry-run] {added} akan diimpor, {skipped} sudah ada, {missing} hilang."
        ),
    }


@router.post("/{session_id}/materials/inject-modul-ajar")
async def inject_session_modul_ajar(
    session_id: str,
    db: AsyncSession = Depends(get_db),
    _: Principal = Depends(require_teacher),
):
    ses = await _get_session_or_404(db, session_id)
    if int(ses.session_number) not in MODUL_AJAR_PRESETS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Preset Modul Ajar hanya tersedia untuk Sesi 1–4 (sesi ini: Sesi {ses.session_number}).",
        )
    return await inject_modul_ajar_for_session(db, ses, dry_run=False)

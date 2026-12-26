"""
LogiTrace: metacognitive measures for the follow-up thesis (master/catatan_keputusan_metodologis.md, KM-08).

Two measures are added to the pre/post-test without changing the treatment:
- a confidence rating (1-4) as part 3 of every test item (three-tier), asked after the answer and the
  reason are chosen; stored in test_responses.confidence (empty = missing, never 0);
- a self-assessment of the nine knowledge components (V01-V09, 1-4) after the pre-test and after the
  post-test, outside the test timer; stored in self_assessments.

Neither measure is shown to students or used by the skripsi analysis (tools/analisis_butir_prepost.py
is unchanged). Formative quizzes get no confidence prompt (a metacognitive prompt during practice would
be an extra treatment). LOGITRACE_METAKOGNISI=off removes both measures and restores the skripsi flow.
"""

import os
from typing import Dict, List, Optional

VERSION = "km08-v1"

CONFIDENCE_SCALE: Dict[int, str] = {
    1: "Tidak yakin (menebak)",
    2: "Kurang yakin",
    3: "Yakin",
    4: "Sangat yakin",
}

CONFIDENCE_PROMPT = {
    "text": "Seberapa yakin kamu bahwa jawaban dan alasanmu benar?",
    "subtext": "Pilih tingkat keyakinan sesuai bagian yang paling membuatmu ragu (jawaban dan alasan harus benar keduanya).",
    "scale": CONFIDENCE_SCALE,
}

SELF_SCALE: Dict[int, str] = {
    1: "Belum mampu",
    2: "Kurang yakin",
    3: "Yakin",
    4: "Sangat yakin",
}

SELF_STEM = "Seberapa yakin kamu mampu melakukan hal berikut?"
SELF_NOTE = ("Jawab sejujurnya sesuai kemampuanmu saat ini. Tidak ada jawaban benar atau salah, "
             "dan jawabanmu tidak memengaruhi nilai.")

# One statement per knowledge component (data/voip/kcs_voip.json), worded as an observable ability.
SELF_ITEMS: List[dict] = [
    {"id": "v01", "kode": "V01", "kc_id": "VOIP_CONCEPT",
     "text": "Menjelaskan komponen VoIP (IP-PBX, IP phone, softphone, ATA/adaptor telepon analog), perbedaan VoIP dengan telepon analog, serta memilih komponen sesuai kebutuhan sambungan."},
    {"id": "v02", "kode": "V02", "kc_id": "VOIP_SIGNALING",
     "text": "Menjelaskan peran protokol SIP dan SCCP beserta port standarnya, pesan dasar SIP (REGISTER, INVITE, BYE), dan kode respons SIP (mis. 200, 401, 403, 404)."},
    {"id": "v03", "kode": "V03", "kc_id": "VOIP_NETWORK",
     "text": "Menyiapkan jaringan untuk VoIP (IP statis server, DHCP dan gateway klien, adapter VM Bridged/NAT) lalu mengujinya dengan ping."},
    {"id": "v04", "kode": "V04", "kc_id": "VOIP_SIM_CISCO",
     "text": "Mengonfigurasi IP phone Cisco di Packet Tracer (DHCP pool dan option 150, telephony-service, ephone-dn, voice VLAN) sampai simulasi panggilan berhasil."},
    {"id": "v05", "kode": "V05", "kc_id": "VOIP_SERVER_SETUP",
     "text": "Menyiapkan server softswitch di Debian (antarmuka jaringan, instalasi paket, layanan DHCP), mencadangkan berkas konfigurasi, dan memeriksa status layanannya berjalan."},
    {"id": "v06", "kode": "V06", "kc_id": "VOIP_DIALPLAN",
     "text": "Membuat extension dan dial plan Asterisk di sip.conf dan extensions.conf dengan kata sandi yang aman, lalu menerapkannya dengan reload/restart."},
    {"id": "v07", "kode": "V07", "kc_id": "VOIP_CLIENT_REG",
     "text": "Mendaftarkan klien VoIP (Zoiper, Yealink, dan ATA) ke server sampai berstatus Registered dan siap melakukan panggilan dua arah."},
    {"id": "v08", "kode": "V08", "kc_id": "VOIP_QOS",
     "text": "Membedakan parameter kualitas suara (latency, jitter, packet loss) dan pemilihan codec, serta menafsirkan hasil ukur jalur jaringan dengan WinMTR."},
    {"id": "v09", "kode": "V09", "kc_id": "VOIP_TROUBLESHOOT",
     "text": "Menemukan dan memperbaiki penyebab gangguan registrasi atau panggilan VoIP secara bertahap (jaringan, registrasi, lalu panggilan) dan memverifikasi dengan panggilan dua arah."},
]

SELF_IDS = [it["id"] for it in SELF_ITEMS]


def enabled() -> bool:
    return os.getenv("LOGITRACE_METAKOGNISI", "on").strip().lower() not in ("off", "0", "false", "no")


def confidence_prompt() -> Optional[dict]:
    """Part 3 of a test item, or None when the thesis measures are switched off."""
    return CONFIDENCE_PROMPT if enabled() else None


def config() -> dict:
    return {
        "enabled": enabled(),
        "version": VERSION,
        "confidence": CONFIDENCE_PROMPT,
        "self_assessment": {"stem": SELF_STEM, "note": SELF_NOTE, "scale": SELF_SCALE,
                            "items": SELF_ITEMS},
    }

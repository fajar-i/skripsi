"""
LogiTrace: research participation consent shown to students before any quiz or test (KM-06).

The student ticks the terms once; the time and the text version are stored on the student row
(students.consent_at, students.consent_version). Without consent the quiz and the pre/post test
refuse to start (403 CONSENT_REQUIRED). The researcher's contact is read from the local .env
(LOGITRACE_RESEARCHER_CONTACT) so it never lands in the public repository.

LOGITRACE_CONSENT=off disables the gate (regression tests; tests/test_consent.py switches it on).
"""

import os

CONSENT_VERSION = "v2-2027-01"

CONSENT_TITLE = "Persetujuan Ikut Serta dalam Penelitian"

CONSENT_SECTIONS = [
    {
        "heading": "Tujuan",
        "body": (
            "LogiTrace dipakai dalam pembelajaran Layanan VoIP sebagai bagian dari penelitian skripsi "
            "dan penelitian lanjutan tesis peneliti pada program percepatan studi (fast track) di prodi "
            "yang sama. Penelitian ini ingin mengetahui apakah latihan adaptif dengan petunjuk bertahap "
            "membantu kemampuan troubleshooting jaringan sekaligus ketepatan keyakinan siswa terhadap "
            "jawabannya (metakognisi)."
        ),
    },
    {
        "heading": "Data yang dicatat",
        "body": (
            "Kode siswa anonim (misalnya std_07), jawaban dan alasan yang kamu pilih, tingkat keyakinan "
            "pada setiap soal tes, penilaian diri atas sembilan topik VoIP setelah tes, lama waktu "
            "menjawab, petunjuk yang kamu buka, serta kapan kamu keluar dari halaman LogiTrace. Yang "
            "dicatat hanya keluar dan kembalinya; apa yang kamu buka di luar LogiTrace tidak dicatat. "
            "Namamu tidak disimpan di aplikasi."
        ),
    },
    {
        "heading": "Layanan AI",
        "body": (
            "Petunjuk disiapkan sebelum pelajaran dengan bantuan layanan AI DeepSeek, lalu ditinjau guru. "
            "Yang dikirim ke layanan itu hanya teks soal dan materi pelajaran. Pilihan jawaban, kunci "
            "jawaban, dan data siswa tidak pernah dikirim."
        ),
    },
    {
        "heading": "Penggunaan hasil dan wawancara opsional",
        "body": (
            "Data diolah tanpa nama dan dilaporkan sebagai hasil kelas atau dengan kode anonim dalam "
            "skripsi, tesis, dan publikasi ilmiah peneliti. Keikutsertaan dalam penelitian tidak "
            "memengaruhi nilai rapormu. Setelah tes akhir, sebagian kecil siswa (sekitar 6–9 siswa) "
            "mungkin diundang mengikuti wawancara singkat terpisah untuk penelitian tesis; wawancara itu "
            "memiliki persetujuan tersendiri dan boleh ditolak tanpa akibat apa pun."
        ),
    },
    {
        "heading": "Hakmu",
        "body": (
            "Kamu boleh menolak atau mundur kapan saja tanpa akibat pada nilai. Bila menolak, kamu tetap "
            "mengikuti pembelajaran bersama teman sekelas dengan lembar kerja, dan datamu tidak dipakai "
            "dalam penelitian. Untuk mundur setelah setuju, beri tahu guru atau peneliti."
        ),
    },
]

CONSENT_CHECKBOX = (
    "Saya sudah membaca keterangan di atas dan setuju ikut serta dalam penelitian ini."
)

NO_CONTACT = "Tanyakan kontak peneliti kepada guru mata pelajaran."


def consent_required() -> bool:
    return os.getenv("LOGITRACE_CONSENT", "on").strip().lower() not in ("off", "0", "false", "no")


def consent_document() -> dict:
    contact = os.getenv("LOGITRACE_RESEARCHER_CONTACT", "").strip()
    return {
        "version": CONSENT_VERSION,
        "title": CONSENT_TITLE,
        "sections": CONSENT_SECTIONS,
        "checkbox": CONSENT_CHECKBOX,
        "contact": contact or NO_CONTACT,
        "required": consent_required(),
    }

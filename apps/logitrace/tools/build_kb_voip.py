"""
LogiTrace: build the VoIP knowledge base (L1) used for retrieval.

Sources (all curriculum content written by the researcher/teacher, no student data):
  - data/voip/kcs_voip.json, indikator_voip.json      KC definitions and competence indicators
  - data/voip/kb/miskonsepsi_voip.json                common misconceptions per KC
  - modul_ajar/old/draf_modul_ajar_voip_v1.md         Lampiran 3 (symptom -> check card), Lampiran 5 (fault scenarios)
  - modul_ajar/rujukan/transkripsi_perintah_jobsheet.md  configuration steps from the school's jobsheets

Usage:
    python tools/build_kb_voip.py
Writes data/voip/kb/kb_voip.json: a list of chunks {id, kc_ids, type, source, text}.
"""

import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.abspath(os.path.join(HERE, ".."))
REPO = os.path.abspath(os.path.join(APP, "..", ".."))
DATA = os.path.join(APP, "data", "voip")
MODUL = os.path.join(REPO, "modul_ajar", "old", "draf_modul_ajar_voip_v1.md")
TRANSKRIPSI = os.path.join(REPO, "modul_ajar", "rujukan", "transkripsi_perintah_jobsheet.md")
OUT = os.path.join(DATA, "kb", "kb_voip.json")

LAYER_KCS = {
    "jaringan": ["VOIP_NETWORK", "VOIP_SERVER_SETUP", "VOIP_TROUBLESHOOT"],
    "instalasi": ["VOIP_SERVER_SETUP"],
    "registrasi": ["VOIP_CLIENT_REG", "VOIP_DIALPLAN", "VOIP_TROUBLESHOOT"],
    "panggilan": ["VOIP_DIALPLAN", "VOIP_QOS", "VOIP_TROUBLESHOOT"],
    "simulasi": ["VOIP_SIM_CISCO"],
}
SECTION_KCS = {
    ("A", 1): ["VOIP_SIM_CISCO"], ("A", 2): ["VOIP_SIM_CISCO", "VOIP_NETWORK"], ("A", 3): ["VOIP_SIM_CISCO", "VOIP_SIGNALING"],
    ("A", 4): ["VOIP_SIM_CISCO"],
    ("B", 1): ["VOIP_SERVER_SETUP"], ("B", 2): ["VOIP_SERVER_SETUP"], ("B", 3): ["VOIP_SERVER_SETUP", "VOIP_NETWORK"],
    ("B", 4): ["VOIP_SERVER_SETUP", "VOIP_NETWORK"], ("B", 5): ["VOIP_SERVER_SETUP"], ("B", 6): ["VOIP_SERVER_SETUP"],
    ("B", 7): ["VOIP_DIALPLAN"], ("B", 8): ["VOIP_DIALPLAN"], ("B", 9): ["VOIP_DIALPLAN"], ("B", 10): ["VOIP_DIALPLAN"],
    ("B", 11): ["VOIP_CLIENT_REG", "VOIP_SIGNALING"],
}


def load(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return json.load(f)


def clean_md(text):
    return re.sub(r"[*`]", "", text).strip()


def table_rows(md, heading):
    start = md.index(heading)
    nxt = md.find("\n### ", start + len(heading))
    block = md[start: nxt if nxt != -1 else None]
    rows = []
    for line in block.splitlines():
        if line.startswith("|") and not re.match(r"^\|[\s:|-]+\|$", line):
            cells = [clean_md(c) for c in line.strip().strip("|").split("|")]
            rows.append(cells)
    return rows[1:]  # drop header


def main():
    chunks = []
    kcs = load("kcs_voip.json")
    for kc in kcs:
        chunks.append({"id": f"kc:{kc['id']}", "kc_ids": [kc["id"]], "type": "konsep",
                       "source": "kcs_voip.json", "text": f"{kc['name']}. {kc['description']}"})
    for ind in load("indikator_voip.json")["indikator"]:
        chunks.append({"id": f"ind:{ind['id']}", "kc_ids": [ind["kc_id"]], "type": "indikator",
                       "source": "indikator_voip.json", "text": ind["rumusan"]})
    for i, m in enumerate(load(os.path.join("kb", "miskonsepsi_voip.json"))["miskonsepsi"], 1):
        chunks.append({"id": f"mis:{i:02d}", "kc_ids": [m["kc_id"]], "type": "miskonsepsi",
                       "source": "miskonsepsi_voip.json", "text": m["teks"]})

    md = open(MODUL, encoding="utf-8").read()
    for i, (lapisan, gejala, cek, perintah) in enumerate(table_rows(md, "### Lampiran 3."), 1):
        chunks.append({"id": f"gejala:{i:02d}", "kc_ids": LAYER_KCS.get(lapisan.lower(), ["VOIP_TROUBLESHOOT"]),
                       "type": "gejala", "source": "modul ajar Lampiran 3 (kartu gejala → cek)",
                       "text": f"Lapisan {lapisan}. Gejala: {gejala}. Cek pertama: {cek}. Perintah/lokasi: {perintah}."})
    for row in table_rows(md, "### Lampiran 5."):
        no, gangguan, lapisan, gejala, perbaikan = row[:5]
        chunks.append({"id": f"skenario:{no}", "kc_ids": LAYER_KCS.get(lapisan.lower(), ["VOIP_TROUBLESHOOT"]) + ["VOIP_TROUBLESHOOT"],
                       "type": "skenario", "source": "modul ajar Lampiran 5 (skenario gangguan)",
                       "text": f"Gangguan: {gangguan}. Gejala: {gejala}. Perbaikan: {perbaikan}."})

    tr = open(TRANSKRIPSI, encoding="utf-8").read()
    part = None
    for blk in re.split(r"\n(?=## |\*\*\d+\. )", tr):
        if blk.startswith("## A."):
            part = "A"
        elif blk.startswith("## B."):
            part = "B"
        m = re.match(r"\*\*(\d+)\. (.+?)\*\*", blk)
        if m and part:
            n = int(m.group(1))
            text = re.sub(r"\s+", " ", clean_md(blk.replace("```", " ")))[:900]
            chunks.append({"id": f"jobsheet:{part}{n:02d}", "kc_ids": SECTION_KCS.get((part, n), ["VOIP_SERVER_SETUP"]),
                           "type": "prosedur", "source": f"transkripsi jobsheet bagian {part}",
                           "text": text})

    for c in chunks:
        c["kc_ids"] = sorted(set(c["kc_ids"]))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False, indent=2)
        f.write("\n")
    by_type = {}
    for c in chunks:
        by_type[c["type"]] = by_type.get(c["type"], 0) + 1
    print(f"{len(chunks)} chunks -> {OUT}  {by_type}")


if __name__ == "__main__":
    main()

"""Tests for the isolated VoIP validator demo seeder (tools/prepare_demo_validator.py)."""

import json
import os
import subprocess
import sys

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def test_cookie_policy_defaults_and_hf_override(monkeypatch):
    sys.path.insert(0, ROOT)
    from backend.app import auth

    monkeypatch.delenv("LOGITRACE_COOKIE_SAMESITE", raising=False)
    monkeypatch.delenv("LOGITRACE_COOKIE_SECURE", raising=False)
    assert auth._cookie_policy() == ("strict", False)

    monkeypatch.setenv("LOGITRACE_COOKIE_SAMESITE", "none")
    assert auth._cookie_policy() == ("none", True)


def test_prepare_demo_refuses_production_db():
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    from prepare_demo_validator import _configure_env

    with pytest.raises(SystemExit):
        _configure_env(os.path.join(ROOT, "logitrace.db"))


def test_prepare_demo_seeds_voip_and_endpoints_work(tmp_path):
    """Run in a fresh subprocess so the demo DB URL and VoIP bank load cleanly."""
    demo_db = tmp_path / "demo_validator.db"
    script = f"""
import os, sys
os.environ['LOGITRACE_DEMO_INJECT_PRAKTIK'] = '0'
sys.path.insert(0, r'{ROOT}')
sys.path.insert(0, os.path.join(r'{ROOT}', 'tools'))

from prepare_demo_validator import prepare_demo_db
res1 = prepare_demo_db(db_path=r'{demo_db}', reset=True)
assert res1['already_prepared'] is False
assert res1['students_seeded'] == 39
assert res1['class_code'] == 'VOIP26'
assert res1['interactions'] > 0
assert res1['sus'] > 0
assert res1['angket'] > 0
assert res1['self_assessments'] == 36

res2 = prepare_demo_db(db_path=r'{demo_db}', reset=False)
assert res2['already_prepared'] is True

os.environ['LOGITRACE_TEACHER_PASSWORD'] = 'test-demo-pw'
os.environ['LOGITRACE_SECRET_KEY'] = 'test-demo-secret'

from fastapi.testclient import TestClient
from backend.app.main import app

with TestClient(app) as client:
    # Fresh student std_01 can log in immediately with demo PIN 1234 + VOIP26
    r = client.post('/api/auth/student/login', json={{
        'student_code': 'std_01', 'pin': '1234', 'class_code': 'VOIP26'
    }})
    assert r.status_code == 200, r.text
    assert r.json()['consent_required'] is True

    # Teacher dashboard loads populated VoIP state, stuck alerts, RTE, focus, tests, SUS & angket
    t = client.post('/api/auth/teacher/login', json={{'password': 'test-demo-pw'}})
    assert t.status_code == 200, t.text
    amb = client.get('/api/teacher/ambient')
    assert amb.status_code == 200, amb.text
    body = amb.json()
    assert body['active_students_count'] == 39
    assert len(body['top_stuck_students']) >= 1
    assert len(body['rapid_guess_students']) >= 1
    assert len(body['app_leave_students']) >= 1
    assert body['session_number'] == 4
    assert body['allowed_kc_ids'] is not None and len(body['allowed_kc_ids']) == 9

    # Verify all 4 fixed VoIP meetings (KM-10) are pre-created with cumulative KC scopes
    ses_resp = client.get('/api/sessions?class_rombel=XI%20TKJ%201')
    assert ses_resp.status_code == 200
    sessions = {{s['session_number']: s for s in ses_resp.json()}}
    assert set(sessions.keys()) == {{1, 2, 3, 4}}
    assert len(sessions[1]['allowed_kc_ids']) == 4
    assert len(sessions[2]['allowed_kc_ids']) == 5
    assert len(sessions[3]['allowed_kc_ids']) == 7
    assert len(sessions[4]['allowed_kc_ids']) == 9
    assert sessions[4]['is_active'] is True

    # Verify /api/teacher/kcs exposes the 4 fixed meeting presets
    kcs_resp = client.get('/api/teacher/kcs')
    assert kcs_resp.status_code == 200
    assert len(kcs_resp.json()['presets']) == 4

    tests_resp = client.get('/api/tests')
    assert tests_resp.status_code == 200
    tests_list = tests_resp.json()
    codes = {{s['code'] for s in tests_list}}
    assert 'PRET01' in codes and 'POST01' in codes

    # Verify KM-08 confidence ratings and 9-KC self-assessments are populated & exportable
    post_test_id = next(s['id'] for s in tests_list if s['code'] == 'POST01')
    post_res = client.get(f'/api/tests/{{post_test_id}}/results')
    assert post_res.status_code == 200
    post_body = post_res.json()
    assert post_body['metakognisi'] is True
    assert len(post_body['students']) == 10
    assert all(st['confidence_answered'] == 24 for st in post_body['students'])

    meta_res = client.get('/api/metakognisi/self/results')
    assert meta_res.status_code == 200
    meta_body = meta_res.json()
    assert meta_body['enabled'] is True
    assert meta_body['n_pre'] == 26 and meta_body['n_post'] == 10 and meta_body['n_both'] == 10

    for csv_ep in ('/api/metakognisi/self/export.csv', '/api/metakognisi/kt-export.csv', '/api/metakognisi/logs-export.csv'):
        csv_r = client.get(csv_ep)
        assert csv_r.status_code == 200 and len(csv_r.text.strip().splitlines()) > 10

    sus_resp = client.get('/api/sus/results')
    assert sus_resp.status_code == 200
    assert sus_resp.json()['summary']['n'] == 10

    angket_resp = client.get('/api/angket/results')
    assert angket_resp.status_code == 200
    assert angket_resp.json()['n_pre'] > 0 and angket_resp.json()['n_post'] > 0

print('DEMO_E2E_PASS')
"""
    proc = subprocess.run(
        [sys.executable, "-c", script],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert proc.returncode == 0, f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    assert "DEMO_E2E_PASS" in proc.stdout

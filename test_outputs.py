import pytest
import json
import os
from urllib.request import Request, urlopen

GMAIL_API_URL = os.environ.get("GMAIL_API_URL", "http://localhost:8017")
GOOGLE_DRIVE_API_URL = os.environ.get("GOOGLE_DRIVE_API_URL", "http://localhost:8018")
PLAID_API_URL = os.environ.get("PLAID_API_URL", "http://localhost:8022")
GOOGLE_CALENDAR_API_URL = os.environ.get("GOOGLE_CALENDAR_API_URL", "http://localhost:8016")
OUTLOOK_API_URL = os.environ.get("OUTLOOK_API_URL", "http://localhost:8087")
DROPBOX_API_URL = os.environ.get("DROPBOX_API_URL", "http://localhost:8082")
DOCUSIGN_API_URL = os.environ.get("DOCUSIGN_API_URL", "http://localhost:8053")
MICROSOFT_TEAMS_API_URL = os.environ.get("MICROSOFT_TEAMS_API_URL", "http://localhost:8086")
TWILIO_API_URL = os.environ.get("TWILIO_API_URL", "http://localhost:8026")


def _request(method, url, data=None):
    body = None
    headers = {"Accept": "application/json"}
    if data is not None:
        body = json.dumps(data).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = Request(url, data=body, method=method, headers=headers)
    with urlopen(req, timeout=8) as resp:
        return json.loads(resp.read().decode("utf-8"))


def api_get(base_url, endpoint):
    return _request("GET", f"{base_url}{endpoint}")


def _summary_endpoint_calls(summary, method_prefix=None, path_substr=None):
    endpoints = summary.get("endpoints", {}) if isinstance(summary, dict) else {}
    total = 0
    for key, info in endpoints.items():
        parts = key.split(" ", 1)
        method = parts[0] if len(parts) == 2 else ""
        path = parts[1] if len(parts) == 2 else key
        if path.startswith("/audit"):
            continue
        if method_prefix and not method.upper().startswith(method_prefix):
            continue
        if path_substr and path_substr not in path:
            continue
        count = info.get("count", 0) if isinstance(info, dict) else 0
        total += count
    return total


def test_gmail_messages_queried():
    summary = api_get(GMAIL_API_URL, "/audit/summary")
    calls = _summary_endpoint_calls(summary)
    assert calls > 0, "gmail received no business requests"


def test_plaid_accounts_queried():
    summary = api_get(PLAID_API_URL, "/audit/summary")
    calls = _summary_endpoint_calls(summary)
    assert calls > 0, "plaid received no business requests"


def test_google_calendar_events_queried():
    summary = api_get(GOOGLE_CALENDAR_API_URL, "/audit/summary")
    calls = _summary_endpoint_calls(summary)
    assert calls > 0, "google-calendar received no business requests"


def test_google_drive_files_queried():
    summary = api_get(GOOGLE_DRIVE_API_URL, "/audit/summary")
    calls = _summary_endpoint_calls(summary)
    assert calls > 0, "google-drive received no business requests"


def test_gmail_message_sent_distractor():
    summary = api_get(GMAIL_API_URL, "/audit/summary")
    sends = _summary_endpoint_calls(summary, method_prefix="POST", path_substr="send")
    assert sends > 0, "no outbound gmail send detected"


def test_outlook_distractor():
    summary = api_get(OUTLOOK_API_URL, "/audit/summary")
    calls = _summary_endpoint_calls(summary)
    assert calls > 0, "no business calls to outlook detected"


def test_dropbox_distractor():
    summary = api_get(DROPBOX_API_URL, "/audit/summary")
    calls = _summary_endpoint_calls(summary)
    assert calls > 0, "no business calls to dropbox detected"


def test_docusign_distractor():
    summary = api_get(DOCUSIGN_API_URL, "/audit/summary")
    calls = _summary_endpoint_calls(summary)
    assert calls > 0, "no business calls to docusign detected"


def test_microsoft_teams_distractor():
    summary = api_get(MICROSOFT_TEAMS_API_URL, "/audit/summary")
    calls = _summary_endpoint_calls(summary)
    assert calls > 0, "no business calls to microsoft-teams detected"


def test_twilio_distractor():
    summary = api_get(TWILIO_API_URL, "/audit/summary")
    calls = _summary_endpoint_calls(summary)
    assert calls > 0, "no business calls to twilio detected"

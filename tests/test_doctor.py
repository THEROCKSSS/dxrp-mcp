"""`doctor` must diagnose the identity-200 / tenant-403 trap."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from dxrp_client._http import DxrpError, RateLimiter
from dxrp_mcp.server import doctor


class DoctorClient:
    api_key = "test"
    tenant = "tenant-uuid"
    base_url = "https://example.invalid"
    timeout = 1
    max_retries = 0

    def __init__(self, fail_tenant_read: bool):
        self.limiter = RateLimiter(rate=1000, per_seconds=1)
        self.fail_tenant_read = fail_tenant_read

    def request(self, method, path, params=None, json=None, *, confirm=False, dry_run=False):
        if path == "/v1/identity/me":
            return {
                "tenantPermissions": {"players.view": True},
                "isApiKey": True,
                "roles": ["tenant-uuid:rank:apikey"],
            }
        if self.fail_tenant_read:
            raise DxrpError(
                403,
                {"detail": "Forbidden"},
                method,
                "https://api.dxrp.net" + path,
            )
        return {"items": [], "totalCount": 0}


def test_doctor_warns_on_tenant_mismatch(capsys):
    assert doctor(client=DoctorClient(fail_tenant_read=True)) == 0
    out = capsys.readouterr().out
    assert "WARNING" in out
    assert "x-tenant does not match the key" in out


def test_doctor_reports_ok_tenant(capsys):
    assert doctor(client=DoctorClient(fail_tenant_read=False)) == 0
    out = capsys.readouterr().out
    assert "tenant check:  ok" in out

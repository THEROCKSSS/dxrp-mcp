"""Contract tests: the generated client against the recorded contract.

Static tests run everywhere. The live tests run only with DXRP_LIVE=1 and a key,
and compare real responses against the shapes recorded in spec/probes.json.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

from tests._live import LIVE_REASON, live_skip

ROOT = Path(__file__).resolve().parent.parent
INV = json.loads((ROOT / "spec" / "inventory.json").read_text(encoding="utf-8"))
MAP = json.loads((ROOT / "spec" / "client_map.json").read_text(encoding="utf-8"))
PROBES = json.loads((ROOT / "spec" / "probes.json").read_text(encoding="utf-8"))

sys.path.insert(0, str(ROOT / "src"))

from dxrp_client import Client
from dxrp_client import operations as ops

# ---------------------------------------------------------------- static


def test_every_operation_has_a_function():
    assert len(MAP) == len(INV["operations"]) == 333
    missing = [op for op in MAP.values() if not hasattr(ops, op)]
    assert not missing, f"generated client is missing: {missing[:5]}"


def test_no_duplicate_function_names():
    names = list(MAP.values())
    assert len(names) == len(set(names))


def test_path_parameters_are_positional_and_typed():
    """A function whose operation has {id} must take `id` as a required arg."""
    for op in INV["operations"]:
        fn = getattr(ops, MAP[op["operation_id"]])
        params = [p["name"] for p in op["parameters"] if p["in"] == "path"]
        code = fn.__code__
        args = list(code.co_varnames[1 : code.co_argcount])
        for name in params:
            snake = re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()
            assert snake in args, f"{fn.__name__} missing path arg {name}"


def test_generated_tree_is_current():
    """Regenerating must produce no diff — the client cannot drift from the inventory."""
    out = subprocess.run(
        [sys.executable, "tools/gen_client.py", "--check"],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    assert out.returncode == 0, out.stdout + out.stderr


# ---------------------------------------------------------------- guards


class _SpyClient(Client):
    """A client that records the request instead of sending it."""

    def __init__(self):
        self.api_key = "test"
        self.tenant = "test"
        self.base_url = "https://example.invalid"
        self.timeout = 1
        self.max_retries = 0
        from dxrp_client._http import RateLimiter

        self.limiter = RateLimiter(rate=1000, per_seconds=1)
        self.sent = []

    def _send(self, method, url, body):  # pragma: no cover - replaced by request()
        self.sent.append((method, url, body))
        return {"ok": True}


def test_writes_are_refused_without_confirm():
    c = _SpyClient()
    with pytest.raises(PermissionError):
        c.request("POST", "/v1/sanctions/player/1", json={"type": 1})
    with pytest.raises(PermissionError):
        c.request("DELETE", "/v1/sanctions/1")


def test_dry_run_never_sends():
    c = _SpyClient()
    out = c.request("POST", "/v1/sanctions/player/1", json={"type": 1}, confirm=True, dry_run=True)
    assert out["dry_run"] is True
    assert out["method"] == "POST"
    assert c.sent == []


def test_dry_run_previews_without_confirm():
    c = _SpyClient()
    out = c.request("POST", "/v1/sanctions/player/1", json={"type": 1}, dry_run=True)
    assert out["dry_run"] is True
    assert c.sent == []


def test_path_values_are_encoded():
    c = _SpyClient()
    ops.players_get(c, "a/b#c")
    assert c.sent and c.sent[0][1].endswith("/a%2Fb%23c")


def test_non_v1_paths_are_refused():
    c = _SpyClient()
    with pytest.raises(ValueError):
        c.request("GET", "/api/v1/players")
    with pytest.raises(ValueError):
        c.request("GET", "/v1/../administration")


def test_base_url_must_be_https():
    with pytest.raises(ValueError):
        Client(api_key="x", tenant="y", base_url="http://example.invalid")


def test_from_dict_maps_camel_case():
    from dxrp_client import models

    for name in dir(models):
        cls = getattr(models, name)
        fields = getattr(cls, "__dataclass_fields__", None)
        if not fields:
            continue
        multi = [f for f in fields if "_" in f]
        if not multi:
            continue
        snake = multi[0]
        camel = "".join(part.capitalize() if i else part for i, part in enumerate(snake.split("_")))
        obj = cls.from_dict({camel: "x"})
        assert getattr(obj, snake) == "x"
        return
    pytest.skip("no multi-word DTO field to exercise")


# ---------------------------------------------------------------- live

LIVE_PROBES = [p for p in PROBES["results"] if p.get("status") == 200 and p.get("shape")]


def test_live_probes_exist():
    """An empty set would make pytest skip with a reason the skip gate cannot record."""
    assert LIVE_PROBES, (
        "spec/probes.json has no 200 probe with a recorded shape; "
        "re-extract the contract before trusting the live checks"
    )


def _keys(shape):
    if shape.get("type") == "array":
        item = shape.get("items") or {}
        return set((item.get("properties") or {}).keys())
    return set((shape.get("properties") or {}).keys())


@live_skip(LIVE_REASON)
@pytest.mark.parametrize(
    "probe",
    LIVE_PROBES,
    ids=lambda p: p["operation_id"],
)
def test_live_shape_matches_probe(probe):
    """The recorded 200 must still return a superset of the recorded keys."""
    client = Client()
    fn = getattr(ops, MAP[probe["operation_id"]])
    # Only parameterless GETs are safe to replay blindly.
    op = next(o for o in INV["operations"] if o["operation_id"] == probe["operation_id"])
    if any(p["in"] == "path" for p in op["parameters"]):
        pytest.skip("needs a live id")
    if op["verb"] != "GET":
        pytest.skip("never replay a non-GET probe")
    payload = fn(client)

    stype = probe["shape"].get("type")
    if stype == "null":
        assert payload is None, f"{probe['operation_id']} recorded null but returned {type(payload).__name__}"
        return
    if stype in ("string", "integer", "number", "boolean"):
        assert isinstance(payload, (str, int, float, bool)), (
            f"{probe['operation_id']} expected {stype}, got {type(payload).__name__}"
        )
        return

    if isinstance(payload, list):
        got = set(payload[0].keys()) if payload and isinstance(payload[0], dict) else set()
    elif isinstance(payload, dict):
        got = set(payload.keys())
    else:
        got = set()
    expected = _keys(probe["shape"])
    missing = expected - got
    assert not missing, f"{probe['operation_id']} lost fields: {missing}"

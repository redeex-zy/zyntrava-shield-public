"""Opt-in actual built UI smoke; separate from synthetic static-serving fixtures."""

import os
import socket
from pathlib import Path

import httpx
import pytest

from zyntrava.desktop import DesktopBackend


@pytest.mark.dashboard
@pytest.mark.skipif(
    not os.environ.get("ZYNTRAVA_TEST_DASHBOARD_ROOT"),
    reason="optional actual dashboard build; see docs/testing.md",
)
def test_actual_built_dashboard_served_with_authenticated_api(tmp_path):
    root = Path(os.environ["ZYNTRAVA_TEST_DASHBOARD_ROOT"])
    assert (root / "apps/dashboard/out/index.html").is_file(), "Build trusted dashboard first"
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    backend = DesktopBackend(tmp_path / "state", port, root=root)
    try:
        backend.start()
        assert backend.runtime is not None
        with httpx.Client(base_url=f"http://127.0.0.1:{port}", trust_env=False) as client:
            response = client.get("/app/")
            assert response.status_code == 200 and "_next/" in response.text
            assert client.get("/overview").status_code == 401
            assert (
                client.get(
                    "/overview",
                    headers={
                        "Authorization": "Bearer " + backend.runtime.operator_token,
                    },
                ).status_code
                == 200
            )
    finally:
        backend.stop()

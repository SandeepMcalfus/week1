from unittest.mock import MagicMock, patch

import pytest
import requests
import fetch_save


def _resp(status, payload=None):
    """Build a fake requests.Response with the given status code and JSON body.
    For 4xx/5xx codes, raise_for_status() raises HTTPError like the real one."""
    r = MagicMock(status_code=status)
    r.json.return_value = payload
    if status >= 400:
        r.raise_for_status.side_effect = requests.HTTPError(response=r)
    return r


def test_retries_then_succeeds():
    """A 503 on the first try is retried, and the second (200) response is returned.
    time.sleep is patched so the test doesn't actually wait."""
    with patch("fetch_save.requests.get", side_effect=[_resp(503), _resp(200, [{"id": 1}])]), \
         patch("fetch_save.time.sleep"):
        assert fetch_save.fetch_json("http://x") == [{"id": 1}]


def test_client_error_not_retried():
    """A 404 is raised immediately and the request is only made once."""
    with patch("fetch_save.requests.get", return_value=_resp(404)) as get:
        with pytest.raises(requests.HTTPError):
            fetch_save.fetch_json("http://x")
        assert get.call_count == 1


def test_main_saves_files(tmp_path):
    """main() with --limit 1 writes data.json and a CSV with a header + 1 row."""
    data = [{"id": 1, "title": "a", "tags": ["x"]}, {"id": 2, "title": "b"}]
    with patch("fetch_save.requests.get", return_value=_resp(200, data)):
        fetch_save.main(["--out", str(tmp_path), "--limit", "1"])
    assert (tmp_path / "data.json").exists()
    assert (tmp_path / "data.csv").read_text().count("\n") == 2

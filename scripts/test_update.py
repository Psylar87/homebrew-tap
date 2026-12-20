import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler

import update


PREVIEW = f'''  url "{update.ARCHIVE}{"a" * 40}.tar.gz"
  version "0.2.0-pre.2"
  sha256 "{"b" * 64}"
  license "MIT"
'''
DIGEST = "f" * 64
RELEASE = dict(tag_name="v0.2.0", draft=False, prerelease=False,
               published_at="2026-12-19", assets=[{"name": "checksums.txt"}])


def response(**fields):
    return io.BytesIO(json.dumps({**RELEASE, **fields}).encode())


class TestUpdate(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, GITHUB_TOKEN="fixture", GITHUB_ACTIONS="true")
        env.start()
        self.addCleanup(env.stop)

    def test_preview_then_stable(self):
        stable = update.update(PREVIEW, "v0.2.0", DIGEST)
        self.assertNotIn('  version "', stable)
        self.assertIn('archive/refs/tags/v0.2.0.tar.gz"', stable)
        self.assertIn(f'sha256 "{DIGEST}"', stable)
        self.assertTrue(stable.endswith('  license "MIT"\n'))
        newer = update.update(stable, "v0.10.0", DIGEST)
        self.assertEqual(update.current(newer), (0, 10, 0, 1))
        for tag in ("v0.10.0", "v0.9.0", "v0.11.0-rc1", "v0.11.0\nbad", "v1.01.0"):
            with self.subTest(tag=tag), self.assertRaises(ValueError):
                update.update(newer, tag, DIGEST)

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            update.update(PREVIEW, "v0.2.0", "invalid")
        with self.assertRaises(ValueError):
            update.update(PREVIEW.replace("sha256", "missing"), "v0.2.0", DIGEST)

    @patch("update.urlopen")
    def test_source_checksum(self, fetch):
        fetch.side_effect = [response(), io.BytesIO(b"test source")]
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "outputs"
            with patch.dict(os.environ, GITHUB_OUTPUT=str(output)):
                update.discover(PREVIEW)
            digest = hashlib.sha256(b"test source").hexdigest()
            self.assertEqual(output.read_text(), f"tag=v0.2.0\ndigest={digest}\n")
        fetch.assert_called_with(update.source("v0.2.0"), timeout=60)
        request = fetch.call_args_list[0].args[0]
        self.assertEqual(request.full_url, "https://api.github.com/repos/Psylar87/gotab/releases/latest")
        self.assertEqual(request.get_header("Authorization"), "Bearer fixture")
        redirected = HTTPRedirectHandler().redirect_request(
            request, None, 302, "Found", {}, "https://example.org/"
        )
        self.assertFalse(redirected.has_header("Authorization"))

    @patch("update.urlopen")
    def test_token_required_only_in_actions(self, fetch):
        del os.environ["GITHUB_TOKEN"]
        with self.assertRaisesRegex(RuntimeError, "GITHUB_TOKEN"):
            update.discover(PREVIEW)
        fetch.assert_not_called()
        del os.environ["GITHUB_ACTIONS"]
        fetch.return_value = response()
        update.discover(update.update(PREVIEW, "v0.2.0", DIGEST))
        self.assertFalse(fetch.call_args.args[0].has_header("Authorization"))

    @patch("update.time.sleep")
    @patch("update.urlopen")
    def test_rate_limit_and_auth_errors(self, fetch, sleep):
        for code, headers, reason, expected in (
            (403, {"X-RateLimit-Remaining": "0"}, "Forbidden", "rate limit"),
            (403, {}, "rate limit exceeded", "rate limit"),
            (429, {"Retry-After": "600"}, "Too Many Requests", "600 seconds"),
            (403, {}, "Forbidden", "HTTP 403"),
            (401, {}, "Unauthorized", "HTTP 401"),
        ):
            with self.subTest(code=code, reason=reason):
                fetch.reset_mock()
                fetch.side_effect = HTTPError("https://api.github.com", code, reason, headers, None)
                with self.assertRaisesRegex(RuntimeError, expected) as error:
                    update.discover(PREVIEW)
                self.assertNotIn("fixture", str(error.exception))
                self.assertEqual(fetch.call_count, 1)
        sleep.assert_not_called()

    @patch("update.time.sleep")
    @patch("update.urlopen")
    def test_bounded_retries(self, fetch, sleep):
        fetch.side_effect = [HTTPError("", 503, "Unavailable", {}, None),
                             URLError("temporary"), response()]
        update.discover(update.update(PREVIEW, "v0.2.0", DIGEST))
        self.assertEqual([c.args[0] for c in sleep.call_args_list], [2, 4])
        fetch.reset_mock()
        fetch.side_effect = [response(), TimeoutError(), TimeoutError(), TimeoutError()]
        with self.assertRaisesRegex(RuntimeError, "source archive.*3 attempts"):
            update.discover(PREVIEW)
        self.assertEqual(fetch.call_count, 4)
        for attempt in fetch.call_args_list[1:]:
            self.assertEqual(attempt.args[0], update.source("v0.2.0"))

    @patch("update.urlopen")
    def test_no_download_when_current_or_unpublished(self, fetch):
        fetch.return_value = response()
        update.discover(update.update(PREVIEW, "v0.2.0", DIGEST))
        for fields in (dict(draft=True), dict(prerelease=True), dict(assets=[]),
                       dict(published_at=None), dict(tag_name="v1.0.0-rc1")):
            fetch.return_value = response(**fields)
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                update.discover(PREVIEW)
        self.assertEqual(fetch.call_count, 6)

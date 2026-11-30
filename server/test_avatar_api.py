import http.client
import importlib.util
import json
import os
import threading
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("avatar_api", os.path.join(os.path.dirname(__file__), "avatar_api.py"))
api = importlib.util.module_from_spec(spec)
spec.loader.exec_module(api)


class ServiceTests(unittest.TestCase):
    def setUp(self):
        self.settings = patch.multiple(api, API_KEY="test-access-key")
        self.settings.start()
        self.server = api.http.server.ThreadingHTTPServer(("127.0.0.1", 0), api.Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.client = http.client.HTTPConnection("127.0.0.1", self.server.server_port)

    def tearDown(self):
        self.client.close()
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.settings.stop()

    def request(self, path, method="GET", body=None, headers=None):
        self.client.request(method, path, body, headers or {})
        response = self.client.getresponse()
        return response.status, json.loads(response.read())

    def test_public_health(self):
        code, body = self.request("/health")
        self.assertEqual(code, 200)
        self.assertEqual(body["status"], "ok")

    def test_protected_routes_reject_missing_or_wrong_keys(self):
        for path, method in (("/budget", "GET"), ("/file/" + "0" * 20 + "/a.obj", "GET"),
                             ("/look", "POST"),
                             ("/test-access-key-wrong/budget", "GET")):
            with self.subTest(path=path):
                self.assertEqual(self.request(path, method)[0], 401)
        self.assertEqual(self.request("/budget", headers={"Authorization": "Bearer wrong"})[0], 401)

    def test_bearer_and_path_auth(self):
        for path, headers in (("/budget", {"Authorization": "Bearer test-access-key"}),
                              ("/test-access-key/budget", {})):
            self.assertEqual(self.request(path, headers=headers)[0], 200)

    def test_missing_cached_file(self):
        self.assertEqual(self.request("/test-access-key/file/" + "0" * 20 + "/a.obj")[0], 404)

    def test_empty_look_request_is_rejected(self):
        self.assertEqual(self.request("/test-access-key/look", "POST")[0], 422)

    def test_missing_key_fails_closed_on_public_listener(self):
        with patch.object(api, "API_KEY", ""), patch.dict(os.environ, {"BLOX_HOST": "0.0.0.0"}):
            self.assertEqual(self.request("/budget")[0], 503)

    def test_ci_key_requires_an_approved_github_workflow(self):
        with patch.object(api, "ci_may_have_key", return_value=False):
            code, body = self.request("/ci-key", "POST", headers={"Authorization": "Bearer invalid"})
        self.assertEqual(code, 403)
        self.assertEqual(body["error"], "not for you")

    def test_ci_key_trusts_only_the_fork_main_build(self):
        claims = {
            "repository": api.CI_REPO,
            "ref": "refs/heads/main",
            "event_name": "push",
            "workflow_ref": api.CI_REPO + "/.github/workflows/build.yml@refs/heads/main",
        }
        self.assertTrue(api.ci_may_have_key("", claims))
        for update in (
            {"repository": "salw2e/roblox-larp"},
            {"ref": "refs/heads/feature"},
            {"event_name": "pull_request"},
            {"workflow_ref": api.CI_REPO + "/.github/workflows/other.yml@refs/heads/main"},
        ):
            with self.subTest(update=update):
                self.assertFalse(api.ci_may_have_key("", {**claims, **update}))

    def test_cookie_from_environment(self):
        with patch.dict(os.environ, {"ROBLOX_COOKIE": "test-cookie"}):
            self.assertEqual(api.cookie(), "test-cookie")

    def test_public_url_uses_deployment_domain_for_production(self):
        self.assertEqual(
            api.public_url("access/key", {
                "REPLIT_DEPLOYMENT": "1",
                "REPLIT_DOMAINS": "salblox.replit.app,custom.example",
                "REPLIT_DEV_DOMAIN": "workspace.replit.dev",
            }),
            "https://salblox.replit.app/access%2Fkey",
        )

    def test_public_url_keeps_development_and_override_behavior(self):
        self.assertEqual(
            api.public_url("access-key", {"REPLIT_DEV_DOMAIN": "workspace.replit.dev"}),
            "https://workspace.replit.dev/access-key",
        )
        self.assertEqual(
            api.public_url("access-key", {"BLOX_PUBLIC": "https://api.example/base/"}),
            "https://api.example/base",
        )


if __name__ == "__main__":
    unittest.main()

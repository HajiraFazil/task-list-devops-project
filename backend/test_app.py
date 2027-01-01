"""Tests for the task API using only Python's standard library."""

import json
import threading
import unittest
from http.server import HTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import app


class QuietTaskHandler(app.TaskHandler):
    def log_message(self, format_string, *args):
        pass


class TaskApiTests(unittest.TestCase):
    def setUp(self):
        app.tasks.clear()
        app.next_id = 1
        self.server = HTTPServer(("127.0.0.1", 0), QuietTaskHandler)
        self.server_thread = threading.Thread(
            target=self.server.serve_forever,
            daemon=True,
        )
        self.server_thread.start()
        host, port = self.server.server_address
        self.base_url = f"http://{host}:{port}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.server_thread.join()

    def request(self, method, path, payload=None):
        data = None
        headers = {}
        if payload is not None:
            data = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"
        request = Request(
            self.base_url + path,
            data=data,
            headers=headers,
            method=method,
        )
        try:
            with urlopen(request) as response:
                return response.status, response.headers, json.load(response)
        except HTTPError as error:
            try:
                return error.code, error.headers, json.load(error)
            finally:
                error.close()

    def add_task(self, title):
        status, _, task = self.request("POST", "/api/tasks", {"title": title})
        self.assertEqual(status, 201)
        return task

    def test_health_endpoint_returns_ok(self):
        status, _, payload = self.request("GET", "/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(payload, {"status": "ok"})

    def test_add_and_list_tasks(self):
        task = self.add_task("Write tests")
        status, _, tasks = self.request("GET", "/api/tasks")
        self.assertEqual(status, 200)
        self.assertEqual(tasks, [task])

    def test_rejects_blank_task_title(self):
        status, _, payload = self.request("POST", "/api/tasks", {"title": "  "})
        self.assertEqual(status, 400)
        self.assertIn("error", payload)

    def test_delete_removes_the_selected_task_and_preserves_others(self):
        first = self.add_task("First task")
        second = self.add_task("Second task")

        status, _, payload = self.request("DELETE", f"/api/tasks/{first['id']}")
        self.assertEqual(status, 200)
        self.assertEqual(payload, {"status": "deleted", "id": first["id"]})

        status, _, tasks = self.request("GET", "/api/tasks")
        self.assertEqual(status, 200)
        self.assertEqual(tasks, [second])

    def test_delete_returns_404_for_unknown_task(self):
        status, _, payload = self.request("DELETE", "/api/tasks/999")
        self.assertEqual(status, 404)
        self.assertEqual(payload, {"error": "Task not found"})

    def test_delete_rejects_invalid_task_ids(self):
        for task_id in ("abc", "0", "-3"):
            with self.subTest(task_id=task_id):
                status, _, payload = self.request("DELETE", f"/api/tasks/{task_id}")
                self.assertEqual(status, 400)
                self.assertIn("error", payload)

    def test_delete_returns_404_for_unmatched_route(self):
        status, _, payload = self.request("DELETE", "/api/other/1")
        self.assertEqual(status, 404)
        self.assertEqual(payload, {"error": "Not found"})

    def test_options_allows_delete(self):
        status, headers, _ = self.request("OPTIONS", "/api/tasks")
        self.assertEqual(status, 200)
        self.assertIn("DELETE", headers["Access-Control-Allow-Methods"])


if __name__ == "__main__":
    unittest.main()

"""A tiny in-memory task API for the DevOps learning project."""

import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer


tasks = []
next_id = 1


class TaskHandler(BaseHTTPRequestHandler):
    def send_json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_json(200, {})

    def do_GET(self):
        if self.path == "/api/health":
            self.send_json(200, {"status": "ok"})
        elif self.path == "/api/tasks":
            self.send_json(200, tasks)
        else:
            self.send_json(404, {"error": "Not found"})

    def do_POST(self):
        global next_id
        if self.path != "/api/tasks":
            self.send_json(404, {"error": "Not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length))
            title = payload.get("title", "").strip()
            if not title:
                self.send_json(400, {"error": "Task title cannot be empty"})
                return
            task = {"id": next_id, "title": title}
            next_id += 1
            tasks.append(task)
            self.send_json(201, task)
        except (ValueError, AttributeError, json.JSONDecodeError):
            self.send_json(400, {"error": "Send a JSON object with a title"})

    def do_DELETE(self):
        global tasks
        prefix = "/api/tasks/"
        if not self.path.startswith(prefix):
            self.send_json(404, {"error": "Not found"})
            return

        task_id_text = self.path[len(prefix):]
        try:
            task_id = int(task_id_text)
            if task_id < 1:
                raise ValueError
        except ValueError:
            self.send_json(400, {"error": "Task id must be a positive integer"})
            return

        for index, task in enumerate(tasks):
            if task["id"] == task_id:
                del tasks[index]
                self.send_json(200, {"status": "deleted", "id": task_id})
                return

        self.send_json(404, {"error": "Task not found"})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    print(f"Task API listening on port {port}", flush=True)
    HTTPServer(("0.0.0.0", port), TaskHandler).serve_forever()

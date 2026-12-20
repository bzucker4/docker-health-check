import http.server
import os
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch
import health


class Checks(unittest.TestCase):
    def inspect_rows(self, rows, file=None, ports=()):
        with patch('health.docker', side_effect=['26', 'overlay2 / local', rows]):
            return list(health.checks('/', file, 24, ports))[3:]

    def test_containers(self):
        rows = 'api running Up (healthy)\ndb running Up (unhealthy)\njob exited Exited (0)\nweb running Up (health: starting)'
        self.assertEqual([ok for ok, _ in self.inspect_rows(rows)], [True, False, False, False])

    def test_empty(self):
        self.assertFalse(self.inspect_rows('')[0][0])

    def test_missing_daemon(self):
        with patch('health.docker', side_effect=OSError):
            self.assertFalse(list(health.checks('/', None, 24, []))[-1][0])

    def test_backup(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'backup'
            def valid():
                return self.inspect_rows('', path)[-1][0]
            self.assertFalse(valid())
            path.touch()
            self.assertFalse(valid())
            path.write_bytes(b'example')
            self.assertTrue(valid())
            os.utime(path, (1, 1))
            self.assertFalse(valid())

    def test_http(self):
        class Handler(http.server.BaseHTTPRequestHandler):
            def do_HEAD(self):
                self.send_response(204)
                self.end_headers()
        with http.server.HTTPServer(('127.0.0.1', 0), Handler) as server:
            server.timeout = 4
            thread = threading.Thread(target=server.handle_request)
            thread.start()
            self.assertTrue(self.inspect_rows('', ports=[server.server_port])[-1][0])
            thread.join()

#!/usr/bin/env python3
"""Atlas Dev Tools • read-only Linux Docker host snapshot."""
import argparse
import http.client
from pathlib import Path
import shutil
import subprocess
import time


def docker(*args):
    return subprocess.run(['docker', '-H', 'unix:///var/run/docker.sock', *args],
                          capture_output=True, text=True, timeout=10, check=True).stdout.strip()


def checks(root, backup, hours, ports):
    disk = shutil.disk_usage(root)
    free = disk.free / disk.total
    yield free >= .15, f'Disk {free:.1%} free (target 15% or more)'
    mem = {s.split(':')[0]: int(s.split()[1]) for s in
           Path('/proc/meminfo').read_text().splitlines()}
    ratio = mem['MemAvailable'] / mem['MemTotal']
    yield ratio >= .10, f'Memory {ratio:.1%} available (target 10% or more)'
    try:
        version = docker('version', '--format', '{{.Server.Version}}')
        drivers = docker('info', '--format', '{{.Driver}} / {{.LoggingDriver}}')
        yield bool(version and drivers), f'Docker {version} • storage / logging: {drivers}'
        rows = docker('ps', '-a', '--format', '{{.Names}} {{.State}} {{.Status}}')
        if not rows:
            yield False, 'No containers found on local Docker daemon'
        for row in rows.splitlines():
            name, state, status = row.split(' ', 2)
            ok = state == 'running' and not any(x in status for x in ('unhealthy', 'starting'))
            label = '' if '(healthy)' in status or not ok else ' • no passing health probe reported'
            yield ok, f'{name}: {status}{label}'
    except (OSError, subprocess.SubprocessError, ValueError):
        yield False, 'Docker check incomplete. Check CLI, local socket and daemon access.'
    if backup:
        try:
            stat = backup.stat()
            age = (time.time() - stat.st_mtime) / 3600
            yield backup.is_file() and stat.st_size > 0 and 0 <= age <= hours, (
                f'Backup {stat.st_size} bytes, {age:.1f} hours old (limit {hours}h)')
        except OSError:
            yield False, 'Backup unavailable. Check file path and permissions.'
    for port in ports:
        conn = http.client.HTTPConnection('127.0.0.1', port, timeout=3)
        try:
            conn.request('HEAD', '/')
            code = conn.getresponse().status
            yield 200 <= code < 400, f'localhost:{port} HEAD / returned {code}'
        except (OSError, http.client.HTTPException):
            yield False, f'localhost:{port} did not answer HTTP HEAD /'
        finally:
            conn.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--disk', default='/')
    parser.add_argument('--backup', type=Path, help='One expected backup file')
    parser.add_argument('--hours', type=int, default=24)
    parser.add_argument('--http', type=int, action='append', default=[], help='Local HTTP port, repeatable')
    a = parser.parse_args()
    if a.hours < 1 or any(not 1 <= p <= 65535 for p in a.http):
        parser.error('Use positive hours and ports 1–65535')
    failed = False
    try:
        for ok, message in checks(a.disk, a.backup, a.hours, a.http):
            print('OK    ' if ok else 'CHECK ', message)
            failed |= not ok
    except (OSError, KeyError, ZeroDivisionError) as exc:
        parser.error(str(exc))
    if not a.backup:
        print('SKIP   Backup file (use --backup)')
    if not a.http:
        print('SKIP   HTTP endpoints (use --http)')
    return int(failed)


if __name__ == '__main__':
    raise SystemExit(main())

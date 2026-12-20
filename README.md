# Docker Health Check

A read-only snapshot for a Linux Docker host. Find a stopped service, a stale backup or a nearly full filesystem before deciding what to investigate next.

## First run

Use Python 3.9+ and a Docker CLI with existing permission to read the local daemon at /var/run/docker.sock. No pip packages, account or remote reporting. Review health.py before running.

```sh
git clone https://github.com/bzucker4/docker-health-check.git
cd docker-health-check
python3 health.py
```

## Check a specific deployment

Replace the paths and ports below with your own. HTTP checks send HEAD / only to loopback. Skip HTTPS-only ports. Run this on the host itself.

```sh
python3 health.py --disk /var/lib/docker --backup /srv/backups/latest.sql.gz --hours 26 --http 3000 --http 8080
```

| Result | What to do |
|---|---|
| Disk below 15% free | Check the relevant mount with df -h and review docker system df before removing anything. |
| Memory below 10% available | Compare with docker stats --no-stream during normal load. |
| CHECK on a container | Inspect docker ps -a. A completed one-off job or a starting service can be expected. Running alone does not prove readiness. |
| Backup warning | Check the scheduled job. File age and size cannot prove recoverability. Test a restore separately. |
| HTTP warning | Confirm the port, protocol and route. A 405 can mean HEAD is unsupported. A 2xx or 3xx response does not test public DNS or TLS. |

Exit 0 means all enabled checks passed, 1 means review a finding, 2 means invalid inputs or host data. SKIP means an optional check was omitted. Rootless and remote Docker sockets are unsupported. Container names may appear in output. Redact before sharing.

Run tests with `python3 -m unittest -v`. They use simulated Docker responses, local files and a loopback HTTP server.

## Need continuous monitoring?

This tool checks once. For traffic analytics and ongoing uptime alerts, see the optional [Atlas Analytics & Uptime Kit](https://whop.com/atlasdevtools/self-hosted-analytics-uptime-kit/). I sell the deployment files for $29 once. Hosting is separate.

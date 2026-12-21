# Docker Health Check

A read-only snapshot for a Linux Docker host. Find a stopped service, a stale backup or a nearly full filesystem before deciding what to investigate next.

**Upgrading Uptime Kuma?** [Use the free v1 to v2 migration checklist](uptime-kuma-v1-to-v2.md) to plan a restore drill and test your alerts.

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

This checker runs once. For a walkthrough, read [how to diagnose a running container that doesn't answer](https://dev.to/bzucker4/docker-says-up-does-your-app-actually-answer-3nhg) or [how to verify a backup](https://dev.to/bzucker4/a-fresh-backup-file-can-still-fail-a-restore-here-are-three-checks-for-docker-hosts-1123).

I sell two optional deployment kits. Both are one-time purchases for your own Linux server. Hosting and domain costs are separate.

| If you want to… | Whop checkout |
| --- | --- |
| Track traffic and downtime with Umami, Uptime Kuma and pgAdmin | [Analytics & Uptime · $29](https://whop.com/checkout/plan_BuB4WZF4kimFO?utm_source=github&utm_medium=referral&utm_campaign=docker_ops&utm_content=checker_kit) |
| Also monitor server metrics, route alerts and rehearse restores | [Self-Hosted Essentials · $59](https://whop.com/checkout/plan_eLapvZZyD639N?utm_source=github&utm_medium=referral&utm_campaign=docker_ops&utm_content=checker_bundle) |

The bundle includes the $29 kit. You only need one purchase.

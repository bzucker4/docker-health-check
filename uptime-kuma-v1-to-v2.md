# Uptime Kuma v1 to v2 on Docker Compose

A restore and migration checklist for a SQLite-backed Kuma instance. Copy the checkboxes into a **private** issue. Keep database files, passwords, webhook URLs and screenshots of settings out of public issues.

## What went wrong in rehearsal

On a Chromebook with about 3.2 GB free in the Linux container, extracting the full v2 image exhausted the disk. The small SQLite test database wasn't the limiting factor. The image layers were. After clearing space, I tested v2 Slim and verified that the original login, named monitor, and both up and down history survived.

The second surprise was timing. The web endpoint responded before first-run setup was ready. I now check that a user can log in and see the expected monitor before declaring a migration complete.

## 1. Identify the deployment before touching it

Run these read-only checks in the existing Compose folder. Substitute your service name for `uptime-kuma`. Confirm you are using the intended Docker context and project.

```sh
docker context show
docker compose ps
docker compose config --images
docker system df
docker_root=$(docker info --format '{{.DockerRootDir}}')
df -h "$docker_root"
```

The last command assumes a local Linux daemon. On Docker Desktop or a remote context, check free space inside the Docker host. Avoid pruning shared resources just to fit an upgrade.

- [ ] Record the v1 image reference, Compose project and mount for `/app/data`.
- [ ] Record a monitor name, its most recent state change and one recent outage.
- [ ] Check whether any monitor needs embedded Chromium. [Compare the official tags](https://github.com/louislam/uptime-kuma/wiki/Docker-Tags) before choosing Slim.
- [ ] Read the [migration notes](https://github.com/louislam/uptime-kuma/wiki/Migration-From-v1-To-v2), including badge changes. Allow time for history conversion.

## 2. Prove you can go back

- [ ] Arrange a maintenance window. Stop Kuma before copying the entire data directory. Keep a protected copy off the host.
- [ ] Restore the copy into an isolated v1 project with its own volume. Block outbound notifications and probes to production systems.
- [ ] Confirm the old credentials work and the recorded monitor exists. If either fails, stop here.

For a standard SQLite backup, this optional check verifies file integrity on a disposable copy. It does not replace the restore test.

```sh
sqlite3 -readonly /path/to/restored/kuma.db 'PRAGMA integrity_check;'
```

Expect `ok`. If you use an external database, follow that database's backup and restore procedure instead.

## 3. Test the upgrade on a copy

- [ ] Upgrade the isolated copy following the upstream guide. Watch the logs and let migration finish without interruption.
- [ ] Check the original login, monitor name and historical up/down transitions. An unexpected blank setup screen is a reason to check your volume mapping.
- [ ] Point a test monitor at a local disposable HTTP service. Stop that service, wait for the configured retries, then restart it. Confirm both transitions.
- [ ] Send a test notification to a receiver you control. Confirm receipt at the destination.
- [ ] Restart Kuma and verify the monitor and history persist. Check any public status pages and badges separately.

If migration is interrupted, restore the pre-upgrade backup into a clean volume before retrying. Never start v1 against a migrated database.

## Related tools

[Docker Health Check](README.md) is free. It can check a local port and backup age. It cannot verify a database migration.

I also sell deployment files for people setting up a server. [Analytics & Uptime costs $29 once](https://whop.com/checkout/plan_BuB4WZF4kimFO?utm_source=github&utm_medium=referral&utm_campaign=docker_ops&utm_content=migration_kit). The [Self-Hosted Essentials Bundle costs $59 once](https://whop.com/checkout/plan_eLapvZZyD639N?utm_source=github&utm_medium=referral&utm_campaign=docker_ops&utm_content=migration_bundle) and adds Monitoring & Alerting and Backup & Recovery. Hosting is separate. Neither purchase is required for this checklist.

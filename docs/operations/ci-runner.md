# Self-hosted Forgejo runner (VM100)

CI is defined in `.forgejo/workflows/ci.yaml` and expects a runner with the
`ubuntu-latest` label. The runner must live on Proxmox (VM100), never on the
Windows PC.

This runbook is the setup that was attempted; it is deliberately explicit so it
can be finished without guessing. It does not contain a registration token.

## Prerequisites

- A dedicated Linux user on the runner host (not the user that owns other
  services), with rootless Podman working: `podman info`.
- The Forgejo host reachable from a container on that host. If the default
  bridge cannot reach it, use `--network host` and `127.0.0.1` as the instance
  URL — this is what failed in the ad-hoc attempt.
- A Forgejo admin account that can mint a runner registration token.

## 1. Registration token

As an admin, either use the Forgejo UI (Site Administration → Actions → Runners →
Create new runner) or:

```bash
curl -fsS -H "Authorization: token $FORGEJO_TOKEN" \
  "https://<forgejo-host>/api/v1/repos/<owner>/<repo>/actions/runners/registration-token"
```

Write the token to a mode-600 file on the runner host. Never put it in this repo,
a shell history, or a service unit.

```bash
umask 077
install -m 600 /dev/null ~/.runner.env
cat > ~/.runner.env <<'EOF'
GITEA_INSTANCE_URL=http://127.0.0.1:3000
GITEA_RUNNER_REGISTRATION_TOKEN=<token>
GITEA_RUNNER_NAME=vm100-runner
GITEA_RUNNER_LABELS=ubuntu-latest:docker,ubuntu-24.04:docker
CONFIG_FILE=/data/config.yaml
EOF
```

## 2. Persistent config

Use a pinned runner image, not `latest` (the Docker Hub `latest` observed was
v0.6.1, which is old). Generate the default config once into the volume:

```bash
podman volume create forgejo-runner-data
podman run --rm --entrypoint sh \
  -v forgejo-runner-data:/data \
  <runner-image> \
  -c "act_runner generate-config > /data/config.yaml"
```

Set the registration file to the persistent volume:

```bash
podman run --rm --entrypoint sh \
  -v forgejo-runner-data:/data \
  <runner-image> \
  -c "sed -i 's|^  file: .runner|  file: /data/.runner|' /data/config.yaml"
```

## 3. Create and start

Mount the rootless Podman socket so job containers work, and use host networking
so the runner can reach Forgejo on loopback:

```bash
podman create --name forgejo-runner \
  --network host \
  --restart unless-stopped \
  --env-file ~/.runner.env \
  -v /run/user/$(id -u)/podman/podman.sock:/var/run/docker.sock \
  -v forgejo-runner-data:/data \
  <runner-image>

podman start forgejo-runner
podman logs -f forgejo-runner
```

Expected: `Registering runner`, then `Runner registered successfully`, then
`Polling the Gitea instance`.

## 4. Verify

```bash
curl -fsS -H "Authorization: token $FORGEJO_TOKEN" \
  "https://<forgejo-host>/api/v1/admin/actions/runners"
```

The runner should be `online` with `ubuntu-latest` in its labels. Push a branch
and open a PR; `.forgejo/workflows/ci.yaml` should start.

## 5. Hygiene

- After registration, remove `~/.runner.env`; the credentials live in
  `/data/.runner` in the volume. Recreate the container with the **non-secret**
  settings kept explicitly, so the token is gone but the generated config is
  still loaded:

  ```bash
  podman rm -f forgejo-runner
  podman create --name forgejo-runner \
    --network host \
    -e CONFIG_FILE=/data/config.yaml \
    -e GITEA_INSTANCE_URL=http://127.0.0.1:3000 \
    -v /run/user/$(id -u)/podman/podman.sock:/var/run/docker.sock \
    -v forgejo-runner-data:/data \
    <runner-image>
  ```

- A rootless container with `--restart unless-stopped` does **not** survive a
  host reboot unless the user's Podman service runs. Enable a systemd user unit
  and linger. A minimal quadlet at
  `~/.config/containers/systemd/forgejo-runner.container`:

  ```ini
  [Unit]
  Description=Forgejo runner

  [Container]
  ContainerName=forgejo-runner
  Image=<runner-image>
  Network=host
  Volume=%t/podman/podman.sock:/var/run/docker.sock
  Volume=forgejo-runner-data:/data
  Environment=CONFIG_FILE=/data/config.yaml
  Environment=GITEA_INSTANCE_URL=http://127.0.0.1:3000

  [Install]
  WantedBy=default.target
  ```

  ```bash
  podman rm -f forgejo-runner
  systemctl --user daemon-reload
  systemctl --user enable --now forgejo-runner
  loginctl enable-linger "$USER"
  ```

  Do not run both the ad-hoc container and the systemd unit: they share the
  name and the volume.
- Keep the image tag pinned and bump it deliberately.
- A runner executes PR code. Keep the repository private or require review
  before workflows run; do not give the runner a user with unrelated secrets.

## Known failure modes

| Symptom | Cause |
|---|---|
| `dial tcp <lan-ip>:3000: connect: connection refused` | Default container network cannot reach the host port; use `--network host` and `127.0.0.1` |
| `open /data/config.yaml: no such file or directory` | Config was never generated into the volume |
| `container state improper` on remove | A previous Podman run was interrupted; stop, kill and remove before recreating |
| Runner offline after reboot | `--restart unless-stopped` was not set, or the user service is not enabled |

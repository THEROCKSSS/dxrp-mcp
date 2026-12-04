# v3: Network operations

**Status: planned.** Builds on the v2 admin bot and the MCP server. Nothing in
this document is implemented or tagged.

## Direction

v3 moves from "an operator can run one action" to "the network runs itself with
operators supervising." The API already exposes most of the read surface; the
work is scheduling, alerting, approvals and multi-tenant safety.

## Planned features

### Scheduled operations

- Restart and broadcast windows with a calendar and a preview.
- Maintenance notices posted to Discord and the game servers.
- A dry-run mode that shows which servers and players are affected.

### Alerting and digests

- Sanction spikes and repeat-offender patterns.
- Server down or population anomalies.
- Daily staff-action digest with API `traceId` links.
- Configurable thresholds per tenant; no alert fatigue by default.

### Multi-server and multi-tenant

- A tenant switcher that never mixes credentials.
- Per-server operator maps and audit channels.
- Explicit "this action affects N servers" confirmation.
- Cross-tenant administration remains out of scope.

### Approval workflows

- High-impact actions (global bans, balance changes, maintenance) can require a
  second operator or a configured approval channel.
- Approval state is recorded with the action, not as a separate ephemeral message.

### Dashboard bridge

- Optional web view for teams that want both Discord and a dashboard.
- The MCP server remains the API source of truth; the bridge does not fork the
  client or the catalog.

## Release slices

| Version | Scope |
|---|---|
| v3.0 | Scheduled broadcasts/restarts, maintenance notices, audit digest |
| v3.1 | Alerting thresholds, server health and sanction anomaly reports |
| v3.2 | Multi-server operator views, per-server approval policies |

## Non-goals

- Cross-tenant administration.
- Backup restore or API-key management.
- Any unreviewed write path or silent identity binding.

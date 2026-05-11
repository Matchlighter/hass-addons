# Kopia Backup

[Kopia](https://kopia.io) is a fast, secure, open-source backup/restore tool with client-side end-to-end encryption, compression, and deduplication. It supports a wide range of storage backends including local disk, NAS, S3, Google Cloud Storage, Azure Blob, Backblaze B2, and more.

## Configuration

### Options

| Option | Required | Default | Description |
|---|---|---|---|
| `server_username` | No | `kopia` | Username for the Kopia web UI (HTTP basic auth) |
| `server_password` | **Yes** | — | Password for the Kopia web UI. Must not be empty. |

### Example

```yaml
server_username: "kopia"
server_password: "a-strong-password"
```

## Accessing the Web UI

Once the addon is running, open a browser and navigate to:

```
http://<your-home-assistant-ip>:51515
```

Log in with the username and password configured above.

## First-time Setup

On first launch, Kopia has no connected repository. Use the web UI to:

1. **Create** a new repository on your chosen storage backend, or  
2. **Connect** to an existing Kopia repository.

The repository configuration is stored in `/data/kopia/repository.config` inside the addon's persistent data volume and will survive addon restarts and updates.

## Storage Access

The addon has read/write access to the following Home Assistant paths:

| Path in container | Description |
|---|---|
| `/backup` | Home Assistant backup files |
| `/media` | Home Assistant media files |
| `/share` | Shared storage |

You can back up any of these directories by pointing Kopia snapshot policies at them.

## Persistent Data

All Kopia state (repository config, cache, and server logs) is stored under `/data/kopia/` which maps to the addon's persistent data volume. This data is retained across addon restarts and updates.

## Notes

- The server runs over plain HTTP (`--insecure`) on port 51515. It is intended for use on a trusted local network. Do **not** expose port 51515 to the internet.
- Repository contents are always encrypted client-side by Kopia regardless of the transport.

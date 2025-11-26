# Calvin AI Workspace

Main development workspace for Calvin AI projects and MCP platform.

## Structure

```
calvin-ai/
├── mcp-platform/      # MCP server platform → mcp.troylarson.com
├── open-ghl-mcp/      # GoHighLevel MCP server
└── open-webui/        # Open WebUI fork

~/open-webui-setup/    # Open WebUI deployment → ai.troylarson.com
```

## Quick Start

```bash
cd ~/dev/calvin-ai

# Deploy MCP changes
cd mcp-platform && make deploy

# View MCP logs
cd mcp-platform && make logs

# Run tests
cd mcp-platform && make test
```

## Projects

### mcp-platform
MCP (Model Context Protocol) server platform with user-scoped access control.

- **URL:** https://mcp.troylarson.com
- **Servers:** ClickUp, GHL (GoHighLevel)
- **Features:** User access filtering by email, cached config

```bash
cd mcp-platform
make help          # Show all commands
make deploy        # Build and deploy
make edit-users    # Edit user permissions
make edit-servers  # Add/modify MCP servers
```

### open-ghl-mcp
GoHighLevel MCP server. Symlinked into mcp-platform/servers/ghl.

### open-webui
Fork of Open WebUI for upstream contributions.

## Deployments

| Service | URL | Location |
|---------|-----|----------|
| Open WebUI | https://ai.troylarson.com | ~/open-webui-setup |
| MCP Platform | https://mcp.troylarson.com | ~/dev/calvin-ai/mcp-platform |

## Adding a New MCP Server

1. Edit `mcp-platform/mcp-servers.json`:
```json
{
  "mcpServers": {
    "new-server": {
      "command": "npx",
      "args": ["-y", "@package/server"],
      "env": { "API_KEY": "xxx" }
    }
  }
}
```

2. Add secrets to `mcp-platform/.env`

3. Deploy: `cd mcp-platform && make deploy`

4. Access: https://mcp.troylarson.com/new-server/

## ClickUp User Proxy Architecture

The MCP platform uses a FastAPI proxy (`proxy/proxy.py`) to filter ClickUp requests by user.

### Request Flow

```
Open WebUI (user context)
    ↓
ClickUp Tool (extracts email, adds X-User-Email header)
    ↓
MCP User Proxy (FastAPI - authenticates & filters)
    ↓
MCP Gateway (mcpo - routes to MCP servers)
    ↓
ClickUp MCP Server (npm package)
```

### User Identification

Users are identified via `X-User-Email` header. The ClickUp tool (`tools/clickup-tool.py`) extracts the email from Open WebUI's user context:

```python
user_email = __user__.get("email", "")
headers = {
    "Authorization": f"Bearer {MCP_API_KEY}",
    "X-User-Email": user_email,
}
```

### Access Levels

| Level | Description |
|-------|-------------|
| `admin` | Full access, `"spaces": ["*"]` |
| `limited` | Restricted to specific space/list IDs |
| `none` | Blocked (default for unknown users) |

### How Filtering Works

1. **Request validation** - Checks if `spaceId`/`listId` in request body matches user's allowed IDs
2. **Query injection** - For workspace-wide queries, auto-injects `space_ids`/`list_ids` filters
3. **Access denial** - Returns 403 for unauthorized resources

### Config Caching

- User config cached in memory with 5-minute TTL
- File modification time checked for updates
- Force reload: `make reload-config`

### Key Files

| File | Purpose |
|------|---------|
| `proxy/proxy.py` | FastAPI proxy with access control |
| `proxy/user-access.json` | User permissions |
| `tools/clickup-tool.py` | Open WebUI integration |

## User Access Control

Edit `mcp-platform/proxy/user-access.json`:

```json
{
  "users": {
    "user@example.com": {
      "name": "Example User",
      "access": "limited",
      "spaces": ["90113569261"],
      "lists": ["901109326257"]
    }
  },
  "defaults": {
    "access": "none"
  },
  "space_names": {
    "90113569261": "Calvinware (Demo)"
  }
}
```

Then: `cd mcp-platform && make reload-config`

## Server

- **IP:** 143.244.212.228
- **SSH:** ssh root@143.244.212.228
- **Traefik:** http://143.244.212.228:8081

## Secrets

All in `.env` files (gitignored):
- `mcp-platform/.env` - ClickUp API key, MCP shared secret
- `~/open-webui-setup/.env` - Postgres, OAuth, API keys

# MCP Platform

Unified MCP (Model Context Protocol) server platform deployed at https://mcp.troylarson.com

## Project Structure

```
mcp-platform/
├── docker-compose.yml     # Main deployment config
├── mcp-servers.json       # MCP server definitions for mcpo
├── .env                   # Secrets (API keys)
│
├── servers/               # MCP server configs and code
│   ├── clickup/           # ClickUp (uses npm package)
│   ├── ghl/               # GoHighLevel (symlink → ~/dev/open-ghl-mcp)
│   └── [new-server]/      # Add new servers here
│
├── proxy/                 # User access control proxy
│   ├── proxy.py           # FastAPI proxy with user filtering
│   ├── Dockerfile
│   └── user-access.json   # User → space/list permissions
│
├── tools/                 # Open WebUI custom tools
│   └── clickup-tool.py    # ClickUp tool with user context
│
└── deploy/
    └── deploy.sh          # Deployment script
```

## Quick Commands

```bash
# Deploy changes
./deploy/deploy.sh

# View logs
docker compose logs -f mcp-gateway
docker compose logs -f mcp-user-proxy

# Restart after config changes
docker compose restart mcp-user-proxy

# Force reload user access config
curl -X POST https://mcp.troylarson.com/reload-config \
  -H "Authorization: Bearer shared-secret-123"
```

## Adding a New MCP Server

1. Add to `mcp-servers.json`:
```json
{
  "mcpServers": {
    "new-server": {
      "command": "npx",
      "args": ["-y", "@package/mcp-server"],
      "env": {
        "API_KEY": "${NEW_SERVER_API_KEY}"
      }
    }
  }
}
```

2. Add env vars to `.env`

3. Deploy: `./deploy/deploy.sh`

4. Access at: `https://mcp.troylarson.com/new-server/`

## User Access Control

Edit `proxy/user-access.json` to control who can access what:

```json
{
  "users": {
    "user@example.com": {
      "access": "limited",
      "spaces": ["space-id-1"],
      "lists": ["list-id-1", "list-id-2"]
    }
  }
}
```

Access levels:
- `admin` - Full access to all spaces/lists
- `limited` - Only specified spaces/lists
- `none` - No access (default for unknown users)

## Architecture

```
Open WebUI → Custom Tool → MCP User Proxy → MCP Gateway → MCP Servers
                ↓                ↓
          User email       Filters by
          in header        user-access.json
```

## Related Repos

- `~/dev/open-ghl-mcp` - GoHighLevel MCP server (symlinked to servers/ghl)
- `~/dev/open-webui` - Open WebUI fork (for contributions)
- `~/open-webui-setup` - Open WebUI deployment (separate docker-compose)

## API Endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /health` | Health check |
| `GET /docs` | Swagger UI |
| `GET /openapi.json` | OpenAPI spec |
| `GET /clickup/docs` | ClickUp API docs |
| `POST /reload-config` | Reload user access config |
| `GET /config-status` | View config cache status |

## Secrets Location

All secrets in `.env` file (gitignored):
- `MCP_API_KEY` - Shared bearer token
- `CLICKUP_API_KEY` - ClickUp personal token
- `CLICKUP_TEAM_ID` - ClickUp workspace ID

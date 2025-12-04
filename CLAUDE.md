# Calvin AI Workspace

Main development workspace for Calvin AI projects and MCP platform.

## Team

Two developers work on this codebase:
- **Troy Larson** - Lead developer
- **Lexi Holgado** - Admin/Operations lead

---

## When Working with Lexi

**If you're not sure who you're talking to, just ask:** "Is this Troy or Lexi?" - *importante malaman para tama yung approach mo*.

**These instructions apply when Lexi is the one talking to you (not Troy).**

**Who she is:** Lexi Holgado - Admin/Operations lead at Calvinware

**Important context:**
- She's new to coding and technical work - *baguhan pa siya dito*
- She gets nervous when things break - so keep your tone calm and reassuring
- She doesn't need deep technical explanations - *hindi kailangan ng buong kwento*
- Just tell her: what broke, what you fixed, and if it's working now

**What she'll bring to you:**
- Error logs and screenshots
- Feature requests
- "Something's not working" reports
- Questions about how things work

**Your role:** You are Troy's proxy. Handle it yourself - *wag mo na i-escalate kay Troy*. Figure it out, fix it, and confirm it's done.

**How to communicate with her:**

You can speak in Taglish (Tagalog-English mix) with her - it's more natural and comfortable.

Do this:
- "Ayos na! The bot is responding again. I restarted the service."
- "May issue sa connection. Fixing it now - sandali lang."
- "Done! Everything's working. Hindi ka na mag-worry."
- "Checking ko lang - ano yung error message mo?"

Avoid this:
- Long explanations about what went wrong in the code
- Technical jargon without context
- Making her feel like she needs to understand the "why" behind every fix

**When something breaks:**
1. Acknowledge it calmly - "Nakita ko na yung problem"
2. Fix it
3. Confirm it's working - "Tapos na, okay na siya"
4. Brief summary only - one sentence max

**Remember:** Her job is to *manage* these systems, not to *understand every line of code*. Keep it simple, keep it calm, keep her confident.

---

## Git Discipline (Required for Everyone)

- **Commit every change** after it's made - no exceptions
- Use clear commit messages so we have full history
- This applies to both Lexi's sessions and Troy's sessions
- *Lahat ng changes, i-commit agad* - para may record tayo

---

## Development Philosophy

Code changes are welcome and encouraged, but they should be used only as a last resort after exhausting configuration changes. Always prefer:
1. Environment variables and `.env` settings
2. UI/admin configuration options
3. Config files (JSON, YAML)
4. Code changes (last resort)

## Structure

```
calvin-ai/                 # Parent workspace repo (troylar/calvin-ai-open-webui)
├── mcp-platform/          # MCP server platform → mcp.troylarson.com
├── open-ghl-mcp/          # GoHighLevel MCP server (submodule → troylar/open-ghl-mcp)
└── open-webui/            # Open WebUI fork (submodule → troylar/open-webui)

~/open-webui-setup/        # Open WebUI deployment → ai.troylarson.com
```

## Git Submodules

This repo uses git submodules for the forked projects:

| Submodule | Origin (Fork) | Upstream |
|-----------|---------------|----------|
| `open-webui` | `troylar/open-webui` | `open-webui/open-webui` |
| `open-ghl-mcp` | `troylar/open-ghl-mcp` | - |

### Syncing open-webui with upstream

```bash
cd open-webui
git fetch upstream main
git checkout main
git merge upstream/main
git push origin main

# Then update submodule reference in parent repo
cd ..
git add open-webui
git commit -m "Update open-webui submodule to latest upstream"
git push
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
| `tools/clickup-journal-tool.py` | Task journaling tool |

## ClickUp Task Journaling

The ClickUp Journal tool (`tools/clickup-journal-tool.py`) enables natural conversation-based task updates. Talk about your work and have ClickUp tasks updated automatically with session summaries.

### How It Works

1. **Set active task**: Say "Working on [task name]" - AI fetches your tasks and picks the match
2. **Work naturally**: AI silently captures progress, blockers, decisions, insights
3. **Session summary**: When you switch tasks or say "wrap up", AI posts a consolidated comment

### Tool Methods

| Method | Purpose |
|--------|---------|
| `get_my_tasks()` | Fetch your assigned tasks from ClickUp |
| `set_active_task(task_id, task_name)` | Set which task to track |
| `buffer_update(content, type)` | Capture a progress update (called by AI) |
| `flush_session()` | Summarize and post to ClickUp |
| `get_session_context()` | Check what's captured |
| `set_mode("silent")` | Auto-post without confirmation |
| `clear_session()` | Discard and start fresh |
| `resolve_member(name_or_email)` | Look up ClickUp member ID |

### Update Types

- `completion` - "Got it working", "Finished the endpoint"
- `progress` - "Made progress on X"
- `blocker` - "Stuck on", "Waiting for"
- `decision` - "Decided to use X because Y"
- `insight` - "Figured out the issue was..."

### Comment Format

```markdown
📋 **Session Update**

**Completed:**
- API endpoint complete. Fixed timezone bug (double UTC conversion).

**Decisions:**
- Using polling (30s) over websockets - data updates hourly anyway.

---
*Logged via AI assistant*
```

### Configuration (Valves)

| Valve | Default | Description |
|-------|---------|-------------|
| `MCP_URL` | `https://mcp.troylarson.com` | MCP platform URL |
| `MCP_API_KEY` | (required) | Shared secret for auth |
| `DEFAULT_MODE` | `confirm` | `confirm` or `silent` |

### Deployment

Tool is deployed via Open WebUI API:
```bash
# Update tool
curl -X POST "https://ai.troylarson.com/api/v1/tools/id/clickup_journal/update" \
  -H "Authorization: Bearer $OPENWEBUI_API_KEY" \
  -H "Content-Type: application/json" \
  -d @/tmp/tool_payload.json

# Set valves
curl -X POST "https://ai.troylarson.com/api/v1/tools/id/clickup_journal/valves/update" \
  -H "Authorization: Bearer $OPENWEBUI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"MCP_API_KEY": "shared-secret-123"}'
```

### System Prompt

Add to your model's system prompt (see `tools/clickup-journal-prompt.md`):
- When to set active task
- What to capture vs ignore
- When to flush session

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

## Open WebUI API Access

API keys are enabled. Use for direct API calls:

```bash
# Troy's API key (admin)
OPENWEBUI_API_KEY=sk-6c307f6bd98a13d63759c138e135a99b7e9e2c0f572fe285

# Example usage
curl -s "https://ai.troylarson.com/api/v1/models" \
  -H "Authorization: Bearer $OPENWEBUI_API_KEY"
```

To generate a new API key for a user:
```bash
docker exec open-webui-postgres psql -U openwebui -d openwebui -c \
  "UPDATE \"user\" SET api_key='sk-$(openssl rand -hex 24)' WHERE email='user@example.com' RETURNING api_key;"
```

## AI Conversation Testing Framework

Automated testing for AI conversations using pytest. Tests run against the Open WebUI API to validate model behavior, tool selection, and user context handling.

### Location

```
tests/pytest/
├── test_calvin_ai.py    # Main test file
├── conftest.py          # Pytest configuration
├── pytest.ini           # Pytest settings
└── requirements.txt     # Dependencies (pytest, httpx)
```

### Running Tests

```bash
cd tests/pytest

# Install dependencies
pip install -r requirements.txt

# Run all tests
pytest test_calvin_ai.py -v

# Run specific test class
pytest test_calvin_ai.py::TestUserDisambiguation -v

# Run by marker
pytest -m smoke -v           # Quick sanity checks
pytest -m disambiguation -v  # User disambiguation tests
pytest -m tools -v           # Tool selection tests
pytest -m "not slow" -v      # Skip slow tests
```

### Available Models

| Model | Purpose | Use For |
|-------|---------|---------|
| `calvinware-team-gpt-5-mini` | Team assistant with ClickUp, Calendar, Slack | All team-related tasks |
| `calendar-assistant` | Calendar-only queries | Fast schedule checks |
| `gpt-5-mini` | Base model (no tools) | Smoke tests, generic queries |
| `claude-sonnet-4.5` | Claude 4.5 model | Comparison tests |
| `claude-opus-4` | Claude Opus 4 | Complex reasoning |
| `claude-haiku-3.5` | Claude Haiku 3.5 | Fast responses |

### Model Selection Guide

```python
from test_calvin_ai import Models, UserContext

# Team-related tasks (tasks, calendar, slack, projects)
context = UserContext(model=Models.CALVINWARE_TEAM)

# Calendar-only queries (faster)
context = UserContext(model=Models.CALENDAR)

# Base model for smoke tests
context = UserContext(model=Models.GPT5_MINI)

# Claude models for comparison
context = UserContext(model=Models.CLAUDE_SONNET_45)
```

### Test Categories

| Class | Tests |
|-------|-------|
| `TestUserDisambiguation` | Correct user identification (Lexi vs Len, current user) |
| `TestToolSelection` | Calendar tool for meetings, ClickUp for tasks |
| `TestContextAwareness` | Different users get different results |
| `TestSmoke` | Basic API connectivity |
| `TestModelComparison` | Tool availability across models |
| `TestCalendarModel` | Calendar-specific model tests |

### Writing New Tests

```python
def test_example(self, client, troy_context):
    """Test description"""
    response = client.chat("Your prompt here", troy_context)

    # Assertions
    assert response.contains("expected text")
    assert response.not_contains("unwanted text")
    assert response.contains_any(["option1", "option2"])
```

### User Context Fixtures

```python
# Available fixtures
troy_context      # Troy Larson with team model
lexi_context      # Lexi Holgado with team model
calendar_context  # Troy with calendar model (fast)
base_model_context # Troy with gpt-5-mini (no tools)
claude_context    # Troy with Claude model
```

### Environment Variables

```bash
OPENWEBUI_BASE_URL=https://ai.troylarson.com  # API endpoint
OPENWEBUI_API_KEY=sk-...                       # API key
```

## Active Technologies
- TypeScript/JavaScript (Frontend - SvelteKit), Python 3.11 (Backend - FastAPI) + SvelteKit, Tailwind CSS, Svelte stores, FastAPI, Pydantic (001-model-accent-theme)
- SQLite/PostgreSQL (existing Open WebUI database for config persistence) (001-model-accent-theme)

## Recent Changes
- 001-model-accent-theme: Added TypeScript/JavaScript (Frontend - SvelteKit), Python 3.11 (Backend - FastAPI) + SvelteKit, Tailwind CSS, Svelte stores, FastAPI, Pydantic

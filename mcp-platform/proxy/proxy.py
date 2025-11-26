#!/usr/bin/env python3
"""
MCP User Proxy - Filters ClickUp access based on user email.
Sits between Open WebUI and the MCP gateway.
"""

import json
import os
import time
import httpx
from fastapi import FastAPI, Request, HTTPException, Header
from fastapi.responses import JSONResponse
from typing import Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="MCP User Proxy", description="Filters MCP access by user")

# Load configuration
CONFIG_PATH = os.getenv("USER_ACCESS_CONFIG", "/config/user-access.json")
MCP_BACKEND_URL = os.getenv("MCP_BACKEND_URL", "http://mcp-gateway:8000")
MCP_API_KEY = os.getenv("MCP_API_KEY", "shared-secret-123")
CONFIG_CACHE_TTL = int(os.getenv("CONFIG_CACHE_TTL", "300"))  # 5 minutes default

# Cache for config
_config_cache = {
    "data": None,
    "mtime": 0,
    "last_check": 0
}

def load_user_config():
    """Load user access configuration with caching."""
    global _config_cache
    now = time.time()

    # Only check file every CONFIG_CACHE_TTL seconds
    if _config_cache["data"] and (now - _config_cache["last_check"]) < CONFIG_CACHE_TTL:
        return _config_cache["data"]

    try:
        # Check if file was modified
        file_mtime = os.path.getmtime(CONFIG_PATH)

        if _config_cache["data"] and file_mtime == _config_cache["mtime"]:
            _config_cache["last_check"] = now
            return _config_cache["data"]

        # Reload config
        with open(CONFIG_PATH) as f:
            config = json.load(f)

        _config_cache["data"] = config
        _config_cache["mtime"] = file_mtime
        _config_cache["last_check"] = now
        logger.info("User access config reloaded")
        return config

    except Exception as e:
        logger.error(f"Failed to load config: {e}")
        if _config_cache["data"]:
            return _config_cache["data"]
        return {"users": {}, "defaults": {"access": "none", "spaces": [], "lists": []}}

def get_user_access(email: str) -> dict:
    """Get access config for a user."""
    config = load_user_config()
    user = config.get("users", {}).get(email.lower())
    if user:
        return user
    return config.get("defaults", {"access": "none", "spaces": [], "lists": []})

def filter_by_space(data: dict, allowed_spaces: list, allowed_lists: list) -> dict:
    """Filter response data to only include allowed spaces/lists."""
    if "*" in allowed_spaces:
        return data  # Admin access

    # Filter logic depends on the response structure
    # This is a simplified version - extend based on actual response formats
    return data

def check_request_access(endpoint: str, body: dict, user_access: dict) -> bool:
    """Check if user has access to perform this request."""
    if user_access.get("access") == "admin":
        return True

    if user_access.get("access") == "none":
        return False

    allowed_spaces = user_access.get("spaces", [])
    allowed_lists = user_access.get("lists", [])

    # Check if request targets allowed space/list
    space_id = body.get("spaceId") or body.get("space_id")
    list_id = body.get("listId") or body.get("list_id")

    if space_id and space_id not in allowed_spaces and "*" not in allowed_spaces:
        return False

    if list_id and list_id not in allowed_lists and "*" not in allowed_spaces:
        # Check if list's space is allowed (would need list->space mapping)
        return False

    return True

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.post("/reload-config")
async def reload_config(authorization: Optional[str] = Header(None)):
    """Force reload the user access config."""
    # Simple auth check
    if authorization != f"Bearer {MCP_API_KEY}":
        raise HTTPException(status_code=401, detail="Unauthorized")

    global _config_cache
    _config_cache["last_check"] = 0  # Force reload on next request
    _config_cache["mtime"] = 0
    config = load_user_config()
    return {"status": "reloaded", "users": list(config.get("users", {}).keys())}

@app.get("/config-status")
async def config_status(authorization: Optional[str] = Header(None)):
    """Get config cache status."""
    if authorization != f"Bearer {MCP_API_KEY}":
        raise HTTPException(status_code=401, detail="Unauthorized")

    return {
        "cached": _config_cache["data"] is not None,
        "last_check": _config_cache["last_check"],
        "file_mtime": _config_cache["mtime"],
        "ttl_seconds": CONFIG_CACHE_TTL,
        "users": list(_config_cache["data"].get("users", {}).keys()) if _config_cache["data"] else []
    }

@app.get("/openapi.json")
async def openapi_spec():
    """Proxy OpenAPI spec."""
    async with httpx.AsyncClient() as client:
        resp = await client.get(
            f"{MCP_BACKEND_URL}/openapi.json",
            headers={"Authorization": f"Bearer {MCP_API_KEY}"}
        )
        return JSONResponse(content=resp.json())

@app.get("/clickup/openapi.json")
async def clickup_openapi_spec():
    """Proxy ClickUp OpenAPI spec."""
    async with httpx.AsyncClient() as client:
        resp = await client.get(
            f"{MCP_BACKEND_URL}/clickup/openapi.json",
            headers={"Authorization": f"Bearer {MCP_API_KEY}"}
        )
        return JSONResponse(content=resp.json())

@app.api_route("/clickup/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def proxy_clickup(
    path: str,
    request: Request,
    x_user_email: Optional[str] = Header(None, alias="X-User-Email"),
    authorization: Optional[str] = Header(None)
):
    """Proxy requests to ClickUp MCP with user filtering."""

    # Get user email from header
    user_email = x_user_email
    if not user_email:
        # Try to extract from authorization if it contains user info
        logger.warning("No X-User-Email header provided")
        raise HTTPException(status_code=401, detail="X-User-Email header required")

    logger.info(f"Request from user: {user_email} to /clickup/{path}")

    # Get user access config
    user_access = get_user_access(user_email)
    logger.info(f"User access level: {user_access.get('access')}")

    if user_access.get("access") == "none":
        raise HTTPException(status_code=403, detail="Access denied")

    # Get request body
    body = {}
    if request.method in ["POST", "PUT"]:
        try:
            body = await request.json()
        except:
            body = {}

    # Check access for this specific request
    if not check_request_access(path, body, user_access):
        raise HTTPException(
            status_code=403,
            detail=f"Access denied to this resource. Allowed spaces: {user_access.get('spaces', [])}"
        )

    # For limited users, inject space/list filters into certain requests
    if user_access.get("access") == "limited":
        allowed_spaces = user_access.get("spaces", [])
        allowed_lists = user_access.get("lists", [])

        # Inject filters for workspace-wide queries
        if path == "get_workspace_tasks" and body:
            if "space_ids" not in body and allowed_spaces:
                body["space_ids"] = allowed_spaces
            if "list_ids" not in body and allowed_lists:
                body["list_ids"] = allowed_lists

        # Filter workspace hierarchy response
        if path == "get_workspace_hierarchy":
            # Will filter the response after getting it
            pass

    # Forward request to MCP backend
    async with httpx.AsyncClient(timeout=60.0) as client:
        url = f"{MCP_BACKEND_URL}/clickup/{path}"
        headers = {"Authorization": f"Bearer {MCP_API_KEY}"}

        if request.method == "GET":
            resp = await client.get(url, headers=headers)
        elif request.method == "POST":
            resp = await client.post(url, headers=headers, json=body)
        elif request.method == "PUT":
            resp = await client.put(url, headers=headers, json=body)
        elif request.method == "DELETE":
            resp = await client.delete(url, headers=headers)
        else:
            raise HTTPException(status_code=405, detail="Method not allowed")

    # Filter response for limited users
    response_data = resp.json() if resp.headers.get("content-type", "").startswith("application/json") else resp.text

    if user_access.get("access") == "limited" and isinstance(response_data, (dict, list)):
        response_data = filter_by_space(
            response_data,
            user_access.get("spaces", []),
            user_access.get("lists", [])
        )

    return JSONResponse(content=response_data, status_code=resp.status_code)

@app.get("/")
async def root():
    return {"service": "MCP User Proxy", "status": "running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

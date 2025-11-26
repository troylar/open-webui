#!/bin/bash
# Deploy MCP Platform to mcp.troylarson.com

set -e

cd "$(dirname "$0")/.."

echo "=== MCP Platform Deployment ==="

# Build and deploy
echo "Building containers..."
docker compose build

echo "Deploying..."
docker compose up -d

echo "Waiting for services..."
sleep 5

# Health check
echo "Checking health..."
curl -s https://mcp.troylarson.com/health || echo "Warning: Health check failed"

echo ""
echo "=== Deployment Complete ==="
echo "MCP Gateway: https://mcp.troylarson.com"
echo "ClickUp API: https://mcp.troylarson.com/clickup"
echo ""
docker compose ps

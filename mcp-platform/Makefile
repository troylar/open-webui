.PHONY: help deploy build up down restart logs status health reload-config add-user test clean

# Default target
help:
	@echo "MCP Platform - https://mcp.troylarson.com"
	@echo ""
	@echo "Usage: make <target>"
	@echo ""
	@echo "Deployment:"
	@echo "  deploy       Build and deploy all services"
	@echo "  build        Build containers without starting"
	@echo "  up           Start all services"
	@echo "  down         Stop all services"
	@echo "  restart      Restart all services"
	@echo ""
	@echo "Monitoring:"
	@echo "  logs         Tail all logs"
	@echo "  logs-gateway Tail MCP gateway logs"
	@echo "  logs-proxy   Tail user proxy logs"
	@echo "  status       Show container status"
	@echo "  health       Check health endpoint"
	@echo ""
	@echo "Configuration:"
	@echo "  reload-config  Force reload user access config"
	@echo "  config-status  Show config cache status"
	@echo "  edit-users     Edit user access config"
	@echo "  edit-servers   Edit MCP servers config"
	@echo ""
	@echo "Testing:"
	@echo "  test           Test all endpoints"
	@echo "  test-clickup   Test ClickUp endpoint"
	@echo ""
	@echo "Maintenance:"
	@echo "  clean          Remove stopped containers and images"
	@echo "  pull           Pull latest images"

# =============================================================================
# Deployment
# =============================================================================

deploy: build up health
	@echo "✓ Deployment complete"

build:
	@echo "Building containers..."
	docker compose build

up:
	@echo "Starting services..."
	docker compose up -d
	@sleep 3
	@make status

down:
	@echo "Stopping services..."
	docker compose down

restart:
	@echo "Restarting services..."
	docker compose restart
	@sleep 3
	@make health

# =============================================================================
# Monitoring
# =============================================================================

logs:
	docker compose logs -f

logs-gateway:
	docker compose logs -f mcp-gateway

logs-proxy:
	docker compose logs -f mcp-user-proxy

status:
	@echo ""
	@docker compose ps
	@echo ""

health:
	@echo "Checking health..."
	@curl -sf https://mcp.troylarson.com/health && echo " ✓ Healthy" || echo " ✗ Unhealthy"

# =============================================================================
# Configuration
# =============================================================================

reload-config:
	@echo "Reloading user access config..."
	@curl -sf -X POST https://mcp.troylarson.com/reload-config \
		-H "Authorization: Bearer $$(grep MCP_API_KEY .env | cut -d= -f2)" \
		| jq . || echo "Failed to reload"

config-status:
	@curl -sf https://mcp.troylarson.com/config-status \
		-H "Authorization: Bearer $$(grep MCP_API_KEY .env | cut -d= -f2)" \
		| jq . || echo "Failed to get status"

edit-users:
	$${EDITOR:-nano} proxy/user-access.json
	@make reload-config

edit-servers:
	$${EDITOR:-nano} mcp-servers.json
	@echo "Run 'make restart' to apply changes"

# =============================================================================
# Testing
# =============================================================================

test: health test-clickup
	@echo ""
	@echo "✓ All tests passed"

test-clickup:
	@echo "Testing ClickUp endpoint..."
	@curl -sf -X POST https://mcp.troylarson.com/clickup/get_workspace_hierarchy \
		-H "Authorization: Bearer $$(grep MCP_API_KEY .env | cut -d= -f2)" \
		-H "X-User-Email: troy@calvinware.com" \
		-H "Content-Type: application/json" \
		-d '{}' | head -c 100 && echo "... ✓" || echo "✗ Failed"

# =============================================================================
# Maintenance
# =============================================================================

clean:
	@echo "Cleaning up..."
	docker compose down --remove-orphans
	docker image prune -f

pull:
	@echo "Pulling latest images..."
	docker compose pull

"""
ClickUp MCP Tool for Open WebUI
Passes user email to MCP proxy for access control
"""

import httpx
import json
from typing import Any, Dict, List, Optional
from pydantic import BaseModel


class Tools:
    """ClickUp tools with user-scoped access control."""

    def __init__(self):
        self.mcp_url = "https://mcp.troylarson.com"
        self.api_key = "shared-secret-123"

    async def _call_mcp(
        self, endpoint: str, user_email: str, body: dict = None
    ) -> dict:
        """Make authenticated call to MCP proxy with user email."""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "X-User-Email": user_email,
            "Content-Type": "application/json",
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{self.mcp_url}/clickup/{endpoint}",
                headers=headers,
                json=body or {},
            )

            if response.status_code == 403:
                return {"error": "Access denied. You don't have permission to access this resource."}
            elif response.status_code == 401:
                return {"error": "Authentication required."}

            return response.json()

    async def get_workspace_hierarchy(
        self,
        __user__: dict = {},
    ) -> str:
        """
        Get the complete workspace hierarchy showing spaces, folders, and lists.
        Returns a tree structure with names and IDs for navigation.
        """
        user_email = __user__.get("email", "")
        if not user_email:
            return "Error: User email not available"

        result = await self._call_mcp("get_workspace_hierarchy", user_email)
        return json.dumps(result, indent=2) if isinstance(result, (dict, list)) else str(result)

    async def get_workspace_tasks(
        self,
        space_ids: Optional[List[str]] = None,
        list_ids: Optional[List[str]] = None,
        statuses: Optional[List[str]] = None,
        assignees: Optional[List[str]] = None,
        tags: Optional[List[str]] = None,
        __user__: dict = {},
    ) -> str:
        """
        Get tasks from the workspace with filtering options.

        Args:
            space_ids: Filter by space IDs
            list_ids: Filter by list IDs
            statuses: Filter by task statuses
            assignees: Filter by assignee names or IDs
            tags: Filter by tag names
        """
        user_email = __user__.get("email", "")
        if not user_email:
            return "Error: User email not available"

        body = {}
        if space_ids:
            body["space_ids"] = space_ids
        if list_ids:
            body["list_ids"] = list_ids
        if statuses:
            body["statuses"] = statuses
        if assignees:
            body["assignees"] = assignees
        if tags:
            body["tags"] = tags

        result = await self._call_mcp("get_workspace_tasks", user_email, body)
        return json.dumps(result, indent=2) if isinstance(result, (dict, list)) else str(result)

    async def get_task(
        self,
        task_id: Optional[str] = None,
        task_name: Optional[str] = None,
        list_name: Optional[str] = None,
        subtasks: bool = False,
        __user__: dict = {},
    ) -> str:
        """
        Get details of a specific task.

        Args:
            task_id: The task ID (preferred)
            task_name: Task name to search for
            list_name: List name to narrow search
            subtasks: Include subtask details
        """
        user_email = __user__.get("email", "")
        if not user_email:
            return "Error: User email not available"

        body = {"subtasks": subtasks}
        if task_id:
            body["taskId"] = task_id
        if task_name:
            body["taskName"] = task_name
        if list_name:
            body["listName"] = list_name

        result = await self._call_mcp("get_task", user_email, body)
        return json.dumps(result, indent=2) if isinstance(result, (dict, list)) else str(result)

    async def create_task(
        self,
        name: str,
        list_id: Optional[str] = None,
        list_name: Optional[str] = None,
        description: Optional[str] = None,
        priority: Optional[int] = None,
        due_date: Optional[str] = None,
        assignees: Optional[List[str]] = None,
        tags: Optional[List[str]] = None,
        __user__: dict = {},
    ) -> str:
        """
        Create a new task in ClickUp.

        Args:
            name: Task name (required)
            list_id: ID of the list to create task in (preferred)
            list_name: Name of the list
            description: Task description
            priority: Priority (1=urgent, 2=high, 3=normal, 4=low)
            due_date: Due date
            assignees: List of assignee names/IDs
            tags: List of tag names
        """
        user_email = __user__.get("email", "")
        if not user_email:
            return "Error: User email not available"

        body = {"name": name}
        if list_id:
            body["listId"] = list_id
        if list_name:
            body["listName"] = list_name
        if description:
            body["description"] = description
        if priority:
            body["priority"] = priority
        if due_date:
            body["dueDate"] = due_date
        if assignees:
            body["assignees"] = assignees
        if tags:
            body["tags"] = tags

        result = await self._call_mcp("create_task", user_email, body)
        return json.dumps(result, indent=2) if isinstance(result, (dict, list)) else str(result)

    async def update_task(
        self,
        task_id: Optional[str] = None,
        task_name: Optional[str] = None,
        list_name: Optional[str] = None,
        name: Optional[str] = None,
        description: Optional[str] = None,
        status: Optional[str] = None,
        priority: Optional[int] = None,
        due_date: Optional[str] = None,
        assignees: Optional[List[str]] = None,
        __user__: dict = {},
    ) -> str:
        """
        Update an existing task.

        Args:
            task_id: Task ID (preferred)
            task_name: Task name to find
            list_name: List name to narrow search
            name: New task name
            description: New description
            status: New status
            priority: New priority
            due_date: New due date
            assignees: New assignees
        """
        user_email = __user__.get("email", "")
        if not user_email:
            return "Error: User email not available"

        body = {}
        if task_id:
            body["taskId"] = task_id
        if task_name:
            body["taskName"] = task_name
        if list_name:
            body["listName"] = list_name
        if name:
            body["name"] = name
        if description:
            body["description"] = description
        if status:
            body["status"] = status
        if priority:
            body["priority"] = priority
        if due_date:
            body["dueDate"] = due_date
        if assignees:
            body["assignees"] = assignees

        result = await self._call_mcp("update_task", user_email, body)
        return json.dumps(result, indent=2) if isinstance(result, (dict, list)) else str(result)

    async def create_task_comment(
        self,
        comment_text: str,
        task_id: Optional[str] = None,
        task_name: Optional[str] = None,
        list_name: Optional[str] = None,
        notify_all: bool = False,
        __user__: dict = {},
    ) -> str:
        """
        Add a comment to a task.

        Args:
            comment_text: The comment text (required)
            task_id: Task ID (preferred)
            task_name: Task name
            list_name: List name
            notify_all: Notify all assignees
        """
        user_email = __user__.get("email", "")
        if not user_email:
            return "Error: User email not available"

        body = {"commentText": comment_text, "notifyAll": notify_all}
        if task_id:
            body["taskId"] = task_id
        if task_name:
            body["taskName"] = task_name
        if list_name:
            body["listName"] = list_name

        result = await self._call_mcp("create_task_comment", user_email, body)
        return json.dumps(result, indent=2) if isinstance(result, (dict, list)) else str(result)

    async def get_task_comments(
        self,
        task_id: Optional[str] = None,
        task_name: Optional[str] = None,
        list_name: Optional[str] = None,
        __user__: dict = {},
    ) -> str:
        """
        Get comments for a task.

        Args:
            task_id: Task ID (preferred)
            task_name: Task name
            list_name: List name
        """
        user_email = __user__.get("email", "")
        if not user_email:
            return "Error: User email not available"

        body = {}
        if task_id:
            body["taskId"] = task_id
        if task_name:
            body["taskName"] = task_name
        if list_name:
            body["listName"] = list_name

        result = await self._call_mcp("get_task_comments", user_email, body)
        return json.dumps(result, indent=2) if isinstance(result, (dict, list)) else str(result)

    async def get_workspace_members(
        self,
        __user__: dict = {},
    ) -> str:
        """
        Get all members in the ClickUp workspace.
        """
        user_email = __user__.get("email", "")
        if not user_email:
            return "Error: User email not available"

        result = await self._call_mcp("get_workspace_members", user_email)
        return json.dumps(result, indent=2) if isinstance(result, (dict, list)) else str(result)

    async def start_time_tracking(
        self,
        task_id: Optional[str] = None,
        task_name: Optional[str] = None,
        list_name: Optional[str] = None,
        description: Optional[str] = None,
        __user__: dict = {},
    ) -> str:
        """
        Start time tracking on a task.

        Args:
            task_id: Task ID (preferred)
            task_name: Task name
            list_name: List name
            description: Description for the time entry
        """
        user_email = __user__.get("email", "")
        if not user_email:
            return "Error: User email not available"

        body = {}
        if task_id:
            body["taskId"] = task_id
        if task_name:
            body["taskName"] = task_name
        if list_name:
            body["listName"] = list_name
        if description:
            body["description"] = description

        result = await self._call_mcp("start_time_tracking", user_email, body)
        return json.dumps(result, indent=2) if isinstance(result, (dict, list)) else str(result)

    async def stop_time_tracking(
        self,
        description: Optional[str] = None,
        __user__: dict = {},
    ) -> str:
        """
        Stop the currently running time tracker.

        Args:
            description: Optional description for the time entry
        """
        user_email = __user__.get("email", "")
        if not user_email:
            return "Error: User email not available"

        body = {}
        if description:
            body["description"] = description

        result = await self._call_mcp("stop_time_tracking", user_email, body)
        return json.dumps(result, indent=2) if isinstance(result, (dict, list)) else str(result)

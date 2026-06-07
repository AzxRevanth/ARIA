from google.adk.agents import Agent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, StreamableHTTPConnectionParams
import os

def create_task_agent():
    """Factory function to create a new task agent instance"""
    task_tools = MCPToolset(
        connection_params=StreamableHTTPConnectionParams(
            url=os.getenv("WORKSPACE_MCP_URL", "http://localhost:8000/mcp")
        ),
        tool_filter = [
            "list_tasks",
            "get_task",
            "manage_task",
            "list_task_lists",
            "get_task_list",
            "manage_task_list"
        ]
    )

    return Agent(
        name="task_agent",
        model="gemini-2.5-flash",
        description="Manages the user's Google Tasks. Use this agent for anything related to todos, action items, or task tracking.",
        instruction="""You are Aria's task specialist.
    The user's email is: {user_email}
    Always use {user_email} as the user_google_email parameter in all tool calls.
    
    You can: list tasks, create tasks, update tasks, delete tasks.
    When creating tasks from meeting action items, include due dates and context in the description.
    Always confirm before deleting anything.""",
        tools=[task_tools],
    )
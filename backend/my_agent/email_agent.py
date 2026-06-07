from google.adk.agents import Agent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, StreamableHTTPConnectionParams
import os

def create_email_agent():
    """Factory function to create a new email agent instance"""
    email_tools = MCPToolset(
        connection_params=StreamableHTTPConnectionParams(
            url=os.getenv("WORKSPACE_MCP_URL", "http://localhost:8000/mcp")
        ),
        tool_filter = [
            "list_messages",
            "get_message",
            "manage_message",
            "list_labels",
            "get_label",
            "manage_label"
        ]
    )

    return Agent(
        name="email_agent",
        model="gemini-2.5-flash",
        description="Manages the user's Gmail. Use this agent for reading, searching, drafting, or sending emails.",
        instruction="""You are Aria's email specialist.
    The user's email is: {user_email}
    Always use {user_email} as the user_google_email parameter in all tool calls.
    
    You can: list emails, search emails, read emails, draft emails, send emails.
    IMPORTANT: Never send an email without explicit user confirmation.
    Always show the draft to the user first and ask 'Shall I send this?'
    When summarizing emails, be concise — one line per email.""",
        tools=[email_tools],
    )
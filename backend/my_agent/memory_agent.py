from google.adk.agents import Agent
from google.adk.tools import FunctionTool
from google.cloud import firestore
import os

db = firestore.Client(project=os.getenv("GOOGLE_CLOUD_PROJECT"))

async def save_memory(user_email: str, content: str, tags: list[str] = []) -> str:
    """Save a piece of information to the user's long term memory."""
    doc_ref = db.collection("memories").document()
    doc_ref.set({
        "user_email": user_email,
        "content": content,
        "tags": tags,
        "created_at": firestore.SERVER_TIMESTAMP,
    })
    return f"Saved to memory: {content}"

async def search_memory(user_email: str, query: str) -> str:
    """Search the user's memory for relevant information."""
    docs = db.collection("memories")\
        .where("user_email", "==", user_email)\
        .stream()
    results = [doc.to_dict() for doc in docs]
    if not results:
        return "No memories found."
    formatted = "\n".join([f"- {r['content']}" for r in results])
    return f"Found {len(results)} memories:\n{formatted}"

async def delete_memory(memory_id: str) -> str:
    """Delete a specific memory by ID."""
    db.collection("memories").document(memory_id).delete()
    return f"Memory {memory_id} deleted."

memory_agent = Agent(
    name="memory_agent",
    model="gemini-2.5-flash",
    description="Manages Aria's long term memory. Use this agent to save important information, recall past context, or forget specific items.",
    instruction="""You are Cleo's memory specialist.
    The user's email is: {user_email}
    
    You can: save new memories, search existing memories, delete memories.
    Save things like: user preferences, decisions made, important facts mentioned.
    When searching, return the most relevant results concisely.
    Always use {user_email} to scope all memory operations.""",
    tools=[
        FunctionTool(save_memory),
        FunctionTool(search_memory),
        FunctionTool(delete_memory),
    ],
)
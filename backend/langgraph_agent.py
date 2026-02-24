import json
import os
from typing import TypedDict, Annotated, Sequence, Dict, Any, List

from dotenv import load_dotenv
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from sqlalchemy.orm import Session

from database import SessionLocal
from models import HCP, HCPInteraction

load_dotenv()

llm = ChatGroq(
    model="gemma2-9b-it",
    temperature=0.7,
    groq_api_key=os.getenv("GROQ_API_KEY"),
)


class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], "conversation messages"]
    current_interaction: Dict[str, Any]
    tool_calls: List[Dict[str, Any]]
    next_action: str


@tool
def log_interaction(
    hcp_name: str,
    interaction_type: str = "Meeting",
    interaction_date: str = None,
    interaction_time: str = None,
    attendees: str = "",
    topics_discussed: str = "",
    materials_shared: str = "",
    samples_distributed: str = "",
    outcomes: str = "",
    follow_up_actions: str = ""
) -> Dict[str, Any]:
    """Log a new HCP interaction with all details."""
    db: Session = SessionLocal()
    try:
        summary_res = llm.invoke([
            HumanMessage(content=f"Summarize this HCP interaction in 2-3 sentences:\nTopics: {topics_discussed}\nOutcomes: {outcomes}\nOnly give the summary.")
        ])
        summary = summary_res.content.strip()

        entity_res = llm.invoke([
            HumanMessage(content=f"Extract entities from this text as JSON with keys: products_mentioned, medical_conditions, key_topics, action_items.\nText: {topics_discussed} {outcomes}\nReturn ONLY valid JSON.")
        ])
        try:
            entities = json.loads(entity_res.content.strip())
        except (json.JSONDecodeError, Exception):
            entities = {}

        sentiment_res = llm.invoke([
            HumanMessage(content=f"Analyze sentiment. Return JSON: {{\"score\": 0.5, \"label\": \"Positive\"}}\nText: {topics_discussed} {outcomes}\nReturn ONLY valid JSON.")
        ])
        try:
            sentiment = json.loads(sentiment_res.content.strip())
        except (json.JSONDecodeError, Exception):
            sentiment = {"score": 0.0, "label": "Neutral"}

        # Store string arrays as JSON list or raw string
        # Simple handling for materials/samples/follow-ups to ensure valid JSON storage
        def parse_to_list(val):
            if not val: return []
            return [val] # Wrap single string in list for now

        obj = HCPInteraction(
            hcp_name=hcp_name,
            interaction_type=interaction_type,
            interaction_date=interaction_date,
            interaction_time=interaction_time,
            attendees=attendees,
            topics_discussed=topics_discussed,
            materials_shared=parse_to_list(materials_shared),
            samples_distributed=parse_to_list(samples_distributed),
            sentiment=sentiment.get("label", "Neutral"),
            outcomes=outcomes,
            follow_up_actions=parse_to_list(follow_up_actions),
            summary=summary,
            extracted_entities=entities,
            sentiment_score=sentiment.get("score", 0.0),
        )
        db.add(obj)
        db.commit()
        db.refresh(obj)

        return {
            "status": "success",
            "action": "log_interaction",
            "data": {
                "id": obj.id,
                "hcp_name": obj.hcp_name,
                "interaction_type": obj.interaction_type,
                "interaction_date": obj.interaction_date,
                "interaction_time": obj.interaction_time,
                "attendees": obj.attendees,
                "topics_discussed": obj.topics_discussed,
                "materials_shared": obj.materials_shared,
                "samples_distributed": obj.samples_distributed,
                "sentiment": obj.sentiment,
                "outcomes": obj.outcomes,
                "follow_up_actions": obj.follow_up_actions,
            },
            "ai_insights": {
                "summary": summary,
                "entities": entities,
                "sentiment": sentiment,
            },
            "message": f"Logged interaction with {hcp_name}",
        }
    except Exception as e:
        db.rollback()
        return {"status": "error", "action": "log_interaction", "message": str(e)}
    finally:
        db.close()


@tool
def edit_interaction(interaction_id: int, updates: Dict[str, Any]) -> Dict[str, Any]:
    """Edit an existing HCP interaction."""
    db: Session = SessionLocal()
    try:
        interaction = db.query(HCPInteraction).filter(HCPInteraction.id == interaction_id).first()
        if not interaction:
            return {"status": "error", "message": f"Interaction {interaction_id} not found"}
        
        for key, value in updates.items():
            if hasattr(interaction, key):
                setattr(interaction, key, value)
        
        db.commit()
        db.refresh(interaction)
        return {
            "status": "success",
            "action": "edit_interaction",
            "interaction_id": interaction_id,
            "updates": updates,
            "message": f"Updated interaction #{interaction_id}",
        }
    except Exception as e:
        db.rollback()
        return {"status": "error", "action": "edit_interaction", "message": str(e)}
    finally:
        db.close()


@tool
def search_hcp(query: str) -> Dict[str, Any]:
    """Search for a Healthcare Professional by name, specialty, or hospital."""
    db: Session = SessionLocal()
    try:
        results = db.query(HCP).filter(
            (HCP.name.ilike(f"%{query}%")) |
            (HCP.specialty.ilike(f"%{query}%")) |
            (HCP.hospital.ilike(f"%{query}%"))
        ).all()
        
        return {
            "status": "success",
            "action": "search_hcp",
            "query": query,
            "results": [
                {
                    "id": h.id,
                    "name": h.name,
                    "specialty": h.specialty,
                    "hospital": h.hospital,
                } for h in results
            ],
            "message": f"Found {len(results)} results for '{query}'",
        }
    except Exception as e:
        return {"status": "error", "action": "search_hcp", "message": str(e)}
    finally:
        db.close()


@tool
def analyze_sentiment(text: str) -> Dict[str, Any]:
    """Perform deep sentiment analysis on HCP interaction notes using LLM."""
    try:
        res = llm.invoke([
            HumanMessage(content=f"Analyze sentiment. Return JSON with: score (-1 to 1), label (Positive/Neutral/Negative), indicators (list), tone (string).\nText: {text}\nReturn ONLY valid JSON.")
        ])
        try:
            analysis = json.loads(res.content.strip())
        except (json.JSONDecodeError, Exception):
            analysis = {"score": 0.0, "label": "Neutral", "indicators": [], "tone": "Unknown"}

        return {"status": "success", "action": "analyze_sentiment", "analysis": analysis}
    except Exception as e:
        return {"status": "error", "action": "analyze_sentiment", "message": str(e)}


@tool
def generate_follow_up(interaction_summary: str) -> Dict[str, Any]:
    """Generate follow-up action items based on an HCP interaction summary."""
    try:
        res = llm.invoke([
            HumanMessage(content=f"Generate 3-5 follow-up actions for this HCP interaction. Return a JSON array with objects: action, priority (High/Medium/Low), timeline, rationale.\nInteraction: {interaction_summary}\nReturn ONLY a valid JSON array.")
        ])
        try:
            follow_ups = json.loads(res.content.strip())
            if not isinstance(follow_ups, list):
                follow_ups = []
        except (json.JSONDecodeError, Exception):
             follow_ups = []

        return {
            "status": "success",
            "action": "generate_follow_up",
            "follow_up_actions": follow_ups,
            "message": f"Generated {len(follow_ups)} follow-up actions",
        }
    except Exception as e:
        return {"status": "error", "action": "generate_follow_up", "message": str(e)}


tools = [log_interaction, edit_interaction, search_hcp, analyze_sentiment, generate_follow_up]
tool_node = ToolNode(tools)


def should_continue(state: AgentState) -> str:
    last = state["messages"][-1]
    if hasattr(last, "tool_calls") and last.tool_calls:
        return "continue"
    return "end"


def call_model(state: AgentState) -> AgentState:
    system = SystemMessage(content="""You are an AI assistant for a pharma CRM system helping sales reps log interactions with Healthcare Professionals (HCPs).

When a user describes a meeting or interaction, call 'log_interaction' with the extracted details.
Extract as many details as possible for the tool arguments.
Always use YYYY-MM-DD for dates and HH:MM for times.
Be professional and concise.""")

    response = llm.bind_tools(tools).invoke([system] + list(state["messages"]))
    return {**state, "messages": list(state["messages"]) + [response]}


def call_tools(state: AgentState) -> AgentState:
    last = state["messages"][-1]
    results = []

    if hasattr(last, "tool_calls") and last.tool_calls:
        tool_messages = tool_node.invoke({"messages": [last]})
        results = tool_messages.get("messages", [])

    return {**state, "tool_calls": results, "messages": list(state["messages"]) + results}


def create_agent():
    graph = StateGraph(AgentState)
    graph.add_node("agent", call_model)
    graph.add_node("tools", call_tools)
    graph.set_entry_point("agent")
    graph.add_conditional_edges("agent", should_continue, {"continue": "tools", "end": END})
    graph.add_edge("tools", "agent")
    return graph.compile()


agent_graph = create_agent()


def process_chat_message(message: str, history: List[Dict[str, str]] = None) -> Dict[str, Any]:
    if history is None:
        history = []

    messages = []
    for msg in history:
        if msg["role"] == "user":
            messages.append(HumanMessage(content=msg["content"]))
        elif msg["role"] == "assistant":
            messages.append(AIMessage(content=msg["content"]))
    messages.append(HumanMessage(content=message))

    result = agent_graph.invoke({
        "messages": messages,
        "current_interaction": {},
        "tool_calls": [],
        "next_action": "",
    })

    tool_results = []
    for msg in result.get("messages", []):
        if isinstance(msg, ToolMessage):
            try:
                content = json.loads(msg.content)
                if isinstance(content, dict):
                    tool_results.append(content)
            except (json.JSONDecodeError, Exception):
                pass

    final = result["messages"][-1]
    
    return {
        "response": final.content if hasattr(final, "content") else str(final),
        "tool_calls": tool_results,
    }
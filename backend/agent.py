"""
LangGraph AI Agent with 5 tools for HCP CRM interactions.

Tools:
1. log_interaction - Log a new HCP interaction
2. edit_interaction - Edit an existing interaction
3. suggest_followups - AI-generated follow-up suggestions
4. analyze_sentiment - Analyze HCP sentiment from conversation
5. summarize_interaction - Summarize interaction details using LLM
"""

import json
import re
from datetime import date, time, datetime
from typing import Annotated, TypedDict, Sequence, Optional
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, ToolMessage
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from config import GROQ_API_KEY, LLM_MODEL, LLM_MODEL_VERSATILE
from database import SessionLocal
from models import Interaction, MaterialShared, SampleDistributed


# ─── LLM Setup ────────────────────────────────────────────────
llm = ChatGroq(
    groq_api_key=GROQ_API_KEY,
    model_name=LLM_MODEL,
    temperature=0.3,
)

llm_versatile = ChatGroq(
    groq_api_key=GROQ_API_KEY,
    model_name=LLM_MODEL_VERSATILE,
    temperature=0.3,
)


def _extract_hcp_name(text: str) -> str:
    patterns = [
        r"\b(?:met with|met|spoke with|called|emailed|visited)\s+(Dr\.?\s+[A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)?)",
        r"\b(Dr\.?\s+[A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)?)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(1).strip()
    return ""


def _extract_interaction_type(text: str) -> str:
    lowered = text.lower()
    if "video call" in lowered or "zoom" in lowered or "teams" in lowered:
        return "Video Call"
    if "conference" in lowered or "congress" in lowered:
        return "Conference"
    if "lunch" in lowered or "dinner" in lowered:
        return "Lunch"
    if "email" in lowered or "emailed" in lowered:
        return "Email"
    if "call" in lowered or "phone" in lowered or "spoke with" in lowered:
        return "Call"
    return "Meeting"


def _extract_segment(text: str, prefixes: list[str]) -> str:
    for prefix in prefixes:
        pattern = rf"\b{prefix}\b\s+([^.,;]+)"
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
    return ""


def _infer_sentiment(text: str) -> str:
    lowered = text.lower()
    positive_markers = ["positive", "interested", "receptive", "engaged", "agreed", "good response"]
    negative_markers = ["negative", "uninterested", "concerned", "hesitant", "rejected", "declined"]

    if any(marker in lowered for marker in negative_markers):
        return "negative"
    if any(marker in lowered for marker in positive_markers):
        return "positive"
    return "neutral"


def _build_followups(data: dict) -> list[str]:
    followups = []
    product_match = re.search(r"\bproduct\s+([A-Z0-9-]+)\b", data.get("topics_discussed", ""), re.IGNORECASE)
    if data.get("outcomes"):
        followups.append(f"Follow up on outcome: {data['outcomes']}")
    if product_match:
        followups.append(f"Send supporting material for Product {product_match.group(1)}")
    if data.get("sentiment") == "positive":
        followups.append("Schedule a follow-up touchpoint within 2 weeks")
    elif data.get("sentiment") == "negative":
        followups.append("Address objections and prepare supporting evidence before the next outreach")
    else:
        followups.append("Send a brief recap and confirm next steps")
    return followups[:3]


def _fallback_interaction_data(user_message: str) -> dict:
    cleaned_message = re.sub(r"\s+", " ", user_message).strip()
    topics = _extract_segment(cleaned_message, ["discussed", "about", "regarding"]) or cleaned_message
    outcomes = _extract_segment(cleaned_message, ["outcome", "outcomes", "agreed", "decided", "result"])
    follow_up_actions = _extract_segment(cleaned_message, ["follow up", "next step", "next steps", "action item", "actions"])
    attendees = _extract_segment(cleaned_message, ["with", "attendees", "along with"])

    data = {
        "hcp_name": _extract_hcp_name(cleaned_message),
        "interaction_type": _extract_interaction_type(cleaned_message),
        "topics_discussed": topics,
        "sentiment": _infer_sentiment(cleaned_message),
        "outcomes": outcomes,
        "follow_up_actions": follow_up_actions,
        "attendees": attendees,
    }
    data["follow_ups"] = _build_followups(data)
    return data


def _fallback_agent_response(user_message: str) -> dict:
    interaction_data = _fallback_interaction_data(user_message)
    response = "I could not reach the AI provider, but I extracted the interaction details and filled the form for you. Review the fields and submit when ready."
    return {
        "response": response,
        "interaction_data": interaction_data,
        "action": "summarized",
    }


# ─── Tool 1: Log Interaction ──────────────────────────────────
@tool
def log_interaction(
    hcp_name: str,
    interaction_type: str = "Meeting",
    interaction_date: str = "",
    interaction_time: str = "",
    attendees: str = "",
    topics_discussed: str = "",
    sentiment: str = "neutral",
    outcomes: str = "",
    follow_up_actions: str = "",
) -> str:
    """Log a new HCP interaction to the database. Use this when the user wants to record a new meeting, call, or email interaction with a Healthcare Professional."""
    db = SessionLocal()
    try:
        if not interaction_date:
            interaction_date = date.today().isoformat()
        if not interaction_time:
            interaction_time = datetime.now().strftime("%H:%M")

        parsed_date = date.fromisoformat(interaction_date)
        parsed_time = time.fromisoformat(interaction_time)

        interaction = Interaction(
            hcp_name=hcp_name,
            interaction_type=interaction_type,
            interaction_date=parsed_date,
            interaction_time=parsed_time,
            attendees=attendees,
            topics_discussed=topics_discussed,
            sentiment=sentiment,
            outcomes=outcomes,
            follow_up_actions=follow_up_actions,
        )
        db.add(interaction)
        db.commit()
        db.refresh(interaction)
        return json.dumps({
            "status": "success",
            "message": f"Interaction with {hcp_name} logged successfully.",
            "interaction_id": interaction.id,
            "data": {
                "hcp_name": hcp_name,
                "interaction_type": interaction_type,
                "date": interaction_date,
                "time": interaction_time,
                "topics_discussed": topics_discussed,
                "sentiment": sentiment,
                "outcomes": outcomes,
                "follow_up_actions": follow_up_actions,
            }
        })
    except Exception as e:
        db.rollback()
        return json.dumps({"status": "error", "message": str(e)})
    finally:
        db.close()


# ─── Tool 2: Edit Interaction ─────────────────────────────────
@tool
def edit_interaction(
    interaction_id: int,
    hcp_name: str = "",
    interaction_type: str = "",
    topics_discussed: str = "",
    sentiment: str = "",
    outcomes: str = "",
    follow_up_actions: str = "",
) -> str:
    """Edit an existing HCP interaction. Use this when the user wants to modify or update a previously logged interaction."""
    db = SessionLocal()
    try:
        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if not interaction:
            return json.dumps({"status": "error", "message": f"Interaction {interaction_id} not found."})

        if hcp_name:
            interaction.hcp_name = hcp_name
        if interaction_type:
            interaction.interaction_type = interaction_type
        if topics_discussed:
            interaction.topics_discussed = topics_discussed
        if sentiment:
            interaction.sentiment = sentiment
        if outcomes:
            interaction.outcomes = outcomes
        if follow_up_actions:
            interaction.follow_up_actions = follow_up_actions

        db.commit()
        return json.dumps({
            "status": "success",
            "message": f"Interaction {interaction_id} updated successfully.",
            "interaction_id": interaction_id,
        })
    except Exception as e:
        db.rollback()
        return json.dumps({"status": "error", "message": str(e)})
    finally:
        db.close()


# ─── Tool 3: Suggest Follow-ups ───────────────────────────────
@tool
def suggest_followups(
    hcp_name: str,
    topics_discussed: str,
    outcomes: str = "",
    interaction_type: str = "Meeting",
) -> str:
    """Generate AI-powered follow-up action suggestions based on the interaction details. Use this after logging an interaction to get smart next-step recommendations."""
    prompt = f"""You are a pharmaceutical sales AI assistant. Based on the following HCP interaction details, suggest 3-5 specific, actionable follow-up actions.

HCP Name: {hcp_name}
Interaction Type: {interaction_type}
Topics Discussed: {topics_discussed}
Outcomes: {outcomes}

Return follow-ups as a JSON array of strings. Each should be a concrete action item.
Example: ["Schedule follow-up meeting in 2 weeks", "Send clinical trial data for Product X"]
Return ONLY the JSON array, no other text."""

    response = llm.invoke([HumanMessage(content=prompt)])
    try:
        followups = json.loads(response.content)
    except json.JSONDecodeError:
        followups = [line.strip("- •").strip() for line in response.content.split("\n") if line.strip()]

    return json.dumps({
        "status": "success",
        "follow_ups": followups,
        "hcp_name": hcp_name,
    })


# ─── Tool 4: Analyze Sentiment ────────────────────────────────
@tool
def analyze_sentiment(
    interaction_text: str,
    hcp_name: str = "",
) -> str:
    """Analyze the sentiment of an HCP interaction from the conversation notes or description. Returns positive, neutral, or negative sentiment with reasoning."""
    prompt = f"""You are an expert at analyzing Healthcare Professional (HCP) interactions for pharmaceutical sales.
Analyze the sentiment of this interaction and classify it as "positive", "neutral", or "negative".

HCP: {hcp_name}
Interaction Notes: {interaction_text}

Return a JSON object with:
- "sentiment": one of "positive", "neutral", "negative"
- "confidence": a number between 0 and 1
- "reasoning": a brief explanation

Return ONLY the JSON object, no other text."""

    response = llm.invoke([HumanMessage(content=prompt)])
    try:
        result = json.loads(response.content)
    except json.JSONDecodeError:
        result = {"sentiment": "neutral", "confidence": 0.5, "reasoning": response.content}

    return json.dumps({"status": "success", **result})


# ─── Tool 5: Summarize Interaction ────────────────────────────
@tool
def summarize_interaction(
    interaction_text: str,
    hcp_name: str = "",
) -> str:
    """Summarize a verbose interaction description into structured data. Extracts key entities like HCP name, topics, products mentioned, sentiment, and outcomes using LLM."""
    prompt = f"""You are a pharmaceutical CRM AI assistant. Parse the following interaction description and extract structured data.

Interaction Description: {interaction_text}
Known HCP (if any): {hcp_name}

Extract and return a JSON object with these fields:
- "hcp_name": string (the healthcare professional's name)
- "interaction_type": string (Meeting, Call, Email, Conference, Lunch, etc.)
- "topics_discussed": string (key discussion points)
- "products_mentioned": array of strings
- "sentiment": "positive" | "neutral" | "negative"
- "outcomes": string (key outcomes or agreements)
- "follow_up_actions": string (next steps)
- "attendees": string (other people present)

Return ONLY the JSON object, no other text. If a field is not mentioned, use empty string or empty array."""

    response = llm_versatile.invoke([HumanMessage(content=prompt)])
    try:
        result = json.loads(response.content)
    except json.JSONDecodeError:
        result = {"raw_summary": response.content}

    return json.dumps({"status": "success", "extracted_data": result})


# ─── LangGraph Agent Setup ────────────────────────────────────

tools = [log_interaction, edit_interaction, suggest_followups, analyze_sentiment, summarize_interaction]


class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]


SYSTEM_PROMPT = """You are an AI assistant for a pharmaceutical CRM system designed for field sales representatives. You help log and manage interactions with Healthcare Professionals (HCPs).

Your capabilities:
1. **Log Interaction**: Record new meetings, calls, emails with HCPs
2. **Edit Interaction**: Modify existing interaction records  
3. **Suggest Follow-ups**: Generate smart follow-up recommendations
4. **Analyze Sentiment**: Determine HCP sentiment from interaction notes
5. **Summarize Interaction**: Parse free-text descriptions into structured data

When a user describes an interaction naturally (e.g., "Met Dr. Smith, discussed Product X efficacy, positive sentiment, shared brochure"), you should:
1. First use summarize_interaction to extract structured data
2. Then use log_interaction to save it
3. Then use suggest_followups to recommend next steps

Always be helpful, professional, and concise. Format responses clearly for the sales rep."""

llm_with_tools = llm_versatile.bind_tools(tools)


def agent_node(state: AgentState):
    messages = state["messages"]
    if not any(isinstance(m, HumanMessage) and m.content.startswith("System:") for m in messages):
        messages = [HumanMessage(content=f"System: {SYSTEM_PROMPT}")] + list(messages)
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}


def should_continue(state: AgentState):
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"
    return END


# Build the graph
tool_node = ToolNode(tools)

workflow = StateGraph(AgentState)
workflow.add_node("agent", agent_node)
workflow.add_node("tools", tool_node)
workflow.set_entry_point("agent")
workflow.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
workflow.add_edge("tools", "agent")

graph = workflow.compile()


async def run_agent(user_message: str, chat_history: list = None) -> dict:
    """Run the LangGraph agent with a user message and return the response."""
    messages = []
    if chat_history:
        for msg in chat_history:
            if msg["role"] == "user":
                messages.append(HumanMessage(content=msg["content"]))
            else:
                messages.append(AIMessage(content=msg["content"]))
    messages.append(HumanMessage(content=user_message))

    try:
        result = await graph.ainvoke({"messages": messages})
    except Exception:
        return _fallback_agent_response(user_message)

    final_messages = result["messages"]
    ai_response = ""
    interaction_data = None
    action_performed = None

    for msg in reversed(final_messages):
        if isinstance(msg, AIMessage) and msg.content:
            ai_response = msg.content
            break
        if isinstance(msg, ToolMessage):
            try:
                tool_result = json.loads(msg.content)
                if tool_result.get("status") == "success":
                    if "interaction_id" in tool_result:
                        interaction_data = tool_result.get("data", tool_result)
                        action_performed = "logged" if "logged" in tool_result.get("message", "") else "updated"
                    elif "extracted_data" in tool_result:
                        interaction_data = tool_result["extracted_data"]
                        action_performed = "summarized"
                    elif "follow_ups" in tool_result:
                        interaction_data = {"follow_ups": tool_result["follow_ups"]}
                        action_performed = "followups"
                    elif "sentiment" in tool_result:
                        interaction_data = tool_result
                        action_performed = "sentiment"
            except (json.JSONDecodeError, KeyError):
                pass

    # If LLM responded but no tools were called, extract data from user message
    if interaction_data is None and ai_response:
        interaction_data = _fallback_interaction_data(user_message)
        action_performed = "summarized"

    # Replace verbose LLM response with concise success message when form is populated
    if interaction_data and action_performed == "summarized":
        fields_filled = []
        if interaction_data.get("hcp_name"):
            fields_filled.append("HCP Name")
        if interaction_data.get("interaction_type"):
            fields_filled.append("Interaction Type")
        if interaction_data.get("sentiment"):
            fields_filled.append("Sentiment")
        if interaction_data.get("topics_discussed"):
            fields_filled.append("Topics")
        if interaction_data.get("outcomes"):
            fields_filled.append("Outcomes")
        if interaction_data.get("attendees"):
            fields_filled.append("Attendees")
        fields_str = ", ".join(fields_filled) if fields_filled else "the form fields"
        ai_response = (
            f"✅ **Interaction logged successfully!** The details ({fields_str}) "
            f"have been automatically populated based on your summary. "
            f"Would you like me to suggest a specific follow-up action, such as scheduling a meeting?"
        )

    return {
        "response": ai_response,
        "interaction_data": interaction_data,
        "action": action_performed,
    }

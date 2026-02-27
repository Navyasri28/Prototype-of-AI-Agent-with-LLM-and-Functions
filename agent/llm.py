"""
LLM Client – wraps the Google Gemini generative-AI SDK.

Exposes a single `call()` function that sends a conversation (list of
messages) to Gemini together with tool declarations and returns the
model's response, which may contain text *or* one-or-more function-call
requests.
"""

import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
_API_KEY = os.getenv("GEMINI_API_KEY", "")
_MODEL_NAME = "gemini-2.0-flash"

if _API_KEY:
    genai.configure(api_key=_API_KEY)


def _build_model(tool_declarations: list[dict] | None = None):
    """Create a GenerativeModel with optional tool declarations."""
    tools = None
    if tool_declarations:
        tools = [genai.protos.Tool(function_declarations=[
            genai.protos.FunctionDeclaration(
                name=t["name"],
                description=t["description"],
                parameters=genai.protos.Schema(
                    type=genai.protos.Type.OBJECT,
                    properties={
                        pname: genai.protos.Schema(
                            type=_map_type(pinfo.get("type", "string")),
                            description=pinfo.get("description", ""),
                        )
                        for pname, pinfo in t.get("parameters", {}).get("properties", {}).items()
                    },
                    required=t.get("parameters", {}).get("required", []),
                ),
            )
            for t in tool_declarations
        ])]

    system_instruction = (
        "You are a helpful AI assistant with access to tools. "
        "When the user asks something that can be answered with a tool, "
        "call the appropriate tool. You may call multiple tools in "
        "sequence to gather the information you need. Always provide "
        "a clear, well-formatted final answer to the user after "
        "gathering all necessary information."
    )

    return genai.GenerativeModel(
        model_name=_MODEL_NAME,
        tools=tools,
        system_instruction=system_instruction,
    )


def _map_type(t: str):
    """Map JSON Schema type strings to Gemini proto types."""
    mapping = {
        "string": genai.protos.Type.STRING,
        "number": genai.protos.Type.NUMBER,
        "integer": genai.protos.Type.INTEGER,
        "boolean": genai.protos.Type.BOOLEAN,
        "array": genai.protos.Type.ARRAY,
        "object": genai.protos.Type.OBJECT,
    }
    return mapping.get(t, genai.protos.Type.STRING)


def call(
    messages: list[dict],
    tool_declarations: list[dict] | None = None,
):
    """
    Send a conversation to Gemini and return the raw response.

    Parameters
    ----------
    messages : list[dict]
        Conversation history. Each dict has ``role`` ("user" | "model" |
        "function") and ``parts``.
    tool_declarations : list[dict] | None
        JSON-schema-style tool declarations for function calling.

    Returns
    -------
    response
        The Gemini ``GenerateContentResponse`` object.
    """
    model = _build_model(tool_declarations)
    # Convert message dicts into Gemini Content protos
    contents = []
    for msg in messages:
        contents.append(
            genai.protos.Content(role=msg["role"], parts=msg["parts"])
        )
    response = model.generate_content(contents)
    return response

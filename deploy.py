"""Create or update the Vapi assistant with the GSC receptionist configuration."""

import json
import sys

import requests

from config import DEPARTMENTS, VAPI_API_KEY, VAPI_PHONE_NUMBER_ID
from system_prompt import build_system_prompt

VAPI_BASE_URL = "https://api.vapi.ai"


def build_assistant_config(server_url: str) -> dict:
    return {
        "name": "GSC Virtual Receptionist",
        "model": {
            "provider": "anthropic",
            "model": "claude-sonnet-4-20250514",
            "messages": [{"role": "system", "content": build_system_prompt()}],
            "tools": [
                {
                    "type": "function",
                    "function": {
                        "name": "transferCall",
                        "description": "Transfer the caller to the appropriate department.",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "department": {
                                    "type": "string",
                                    "enum": list(DEPARTMENTS.keys()),
                                    "description": "The department to transfer to.",
                                },
                            },
                            "required": ["department"],
                        },
                    },
                },
                {
                    "type": "function",
                    "function": {
                        "name": "collectContactInfo",
                        "description": (
                            "Collect the caller's contact info for a callback when "
                            "the department is unavailable."
                        ),
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "name": {
                                    "type": "string",
                                    "description": "Caller's full name.",
                                },
                                "phone": {
                                    "type": "string",
                                    "description": "Caller's phone number.",
                                },
                                "address": {
                                    "type": "string",
                                    "description": "Project or service address, if relevant.",
                                },
                                "reason": {
                                    "type": "string",
                                    "description": "One-sentence description of what they need.",
                                },
                                "department": {
                                    "type": "string",
                                    "enum": list(DEPARTMENTS.keys()),
                                    "description": "The department the message is for.",
                                },
                            },
                            "required": ["name", "phone", "reason", "department"],
                        },
                    },
                },
            ],
        },
        "voice": {
            "provider": "11labs",
            "voiceId": "21m00Tcm4TlvDq8ikWAM",
        },
        "firstMessage": f"Thank you for calling {DEPARTMENTS['front_desk']['name'].split('/')[0].strip()}. How can I help you today?",
        "serverUrl": server_url,
        "endCallMessage": "Thank you for calling. Have a great day!",
    }


def create_assistant(server_url: str) -> dict:
    config = build_assistant_config(server_url)
    resp = requests.post(
        f"{VAPI_BASE_URL}/assistant",
        headers={"Authorization": f"Bearer {VAPI_API_KEY}"},
        json=config,
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()


def update_assistant(assistant_id: str, server_url: str) -> dict:
    config = build_assistant_config(server_url)
    resp = requests.patch(
        f"{VAPI_BASE_URL}/assistant/{assistant_id}",
        headers={"Authorization": f"Bearer {VAPI_API_KEY}"},
        json=config,
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()


def list_assistants() -> list:
    resp = requests.get(
        f"{VAPI_BASE_URL}/assistant",
        headers={"Authorization": f"Bearer {VAPI_API_KEY}"},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()


def main():
    if len(sys.argv) < 2:
        print("Usage: python deploy.py <server_url> [--update <assistant_id>]")
        print("  server_url: Your public webhook URL (e.g. https://your-domain.com/vapi/webhook)")
        print("  --update <id>: Update an existing assistant instead of creating a new one")
        sys.exit(1)

    server_url = sys.argv[1]

    if "--update" in sys.argv:
        idx = sys.argv.index("--update")
        assistant_id = sys.argv[idx + 1]
        result = update_assistant(assistant_id, server_url)
        print(f"Updated assistant: {result['id']}")
    else:
        result = create_assistant(server_url)
        print(f"Created assistant: {result['id']}")

    print(json.dumps(result, indent=2))

    if VAPI_PHONE_NUMBER_ID:
        print(f"\nTo attach phone number {VAPI_PHONE_NUMBER_ID}, use the Vapi dashboard.")


if __name__ == "__main__":
    main()

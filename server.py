import json
import logging
from datetime import datetime, timezone

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from config import DEPARTMENTS

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="GSC Voice Assistant — Vapi Webhook Server")

messages: list[dict] = []


@app.post("/vapi/webhook")
async def vapi_webhook(request: Request):
    body = await request.json()
    event_type = body.get("message", {}).get("type", "")

    if event_type == "tool-calls":
        return handle_tool_calls(body)

    if event_type == "end-of-call-report":
        handle_end_of_call(body)

    return JSONResponse(content={"ok": True})


def handle_tool_calls(body: dict) -> JSONResponse:
    tool_calls = body.get("message", {}).get("toolCallList", [])
    results = []

    for tool_call in tool_calls:
        fn_name = tool_call.get("function", {}).get("name", "")
        fn_args = tool_call.get("function", {}).get("arguments", {})
        tool_call_id = tool_call.get("id", "")

        if fn_name == "transferCall":
            result = handle_transfer(fn_args)
        elif fn_name == "collectContactInfo":
            result = handle_collect_contact(fn_args)
        else:
            result = {"error": f"Unknown function: {fn_name}"}

        results.append({"toolCallId": tool_call_id, "result": json.dumps(result)})

    return JSONResponse(content={"results": results})


def handle_transfer(args: dict) -> dict:
    department = args.get("department", "front_desk")
    dept_info = DEPARTMENTS.get(department)

    if not dept_info:
        return {
            "status": "error",
            "message": f"Unknown department: {department}. Routing to Front Desk.",
            "destination": DEPARTMENTS["front_desk"]["extension"],
        }

    logger.info("Transferring call to %s (ext. %s)", dept_info["name"], dept_info["extension"])
    return {
        "status": "success",
        "destination": dept_info["extension"],
        "department": dept_info["name"],
    }


def handle_collect_contact(args: dict) -> dict:
    message = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "name": args.get("name", ""),
        "phone": args.get("phone", ""),
        "address": args.get("address", ""),
        "reason": args.get("reason", ""),
        "department": args.get("department", ""),
    }
    messages.append(message)
    logger.info("Message taken for %s: %s", message["department"], message["name"])
    return {"status": "success", "message": "Contact info collected. The team will follow up."}


def handle_end_of_call(body: dict):
    report = body.get("message", {})
    logger.info(
        "Call ended — duration: %ss, cost: $%s",
        report.get("durationSeconds", "?"),
        report.get("cost", "?"),
    )

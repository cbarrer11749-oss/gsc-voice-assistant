# GSC Voice Assistant

A Vapi-powered virtual receptionist for a generator sales and service company. Routes incoming phone calls to the right department — Sales, Installation, Permitting, Service, or Accounting — with emergency detection and message-taking when a department is unavailable.

## Architecture

```
Caller → Vapi (voice + telephony) → Claude (conversation) → Webhook server (tool handling)
```

- **Vapi** handles speech-to-text, text-to-speech, and the phone connection
- **Claude** runs the conversation using the system prompt in `system_prompt.py`
- **FastAPI server** (`server.py`) processes tool calls — transferring calls and collecting contact info

## Setup

1. Copy the environment template and fill in your keys:

```bash
cp .env.example .env
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Start the webhook server:

```bash
uvicorn server:app --host 0.0.0.0 --port 8000
```

4. Expose it publicly (for development, use ngrok or similar):

```bash
ngrok http 8000
```

5. Deploy the assistant to Vapi:

```bash
python deploy.py https://your-ngrok-url.ngrok.io/vapi/webhook
```

## Configuration

All settings are in `.env`. Key values to configure before going live:

| Variable | Description |
|---|---|
| `VAPI_API_KEY` | Your Vapi API key (from dashboard.vapi.ai) |
| `COMPANY_NAME` | Company name used in the greeting |
| `FRONT_DESK_EXT` | Front desk / sales extension |
| `INSTALLATION_EXT` | Installation department extension |
| `PERMITTING_EXT` | Permitting department extension |
| `SERVICE_EXT` | Service department extension |
| `ACCOUNTING_EXT` | Accounting department extension |
| `SERVICE_AREA` | Counties and cities the company serves |

## Running tests

```bash
python -m pytest tests/ -v
```

## Project structure

```
├── config.py            # Loads .env and defines department routing table
├── system_prompt.py     # Builds the Claude system prompt from config
├── server.py            # FastAPI webhook server for Vapi tool calls
├── deploy.py            # Creates/updates the Vapi assistant via API
├── requirements.txt     # Python dependencies
├── .env.example         # Environment variable template
└── tests/
    ├── test_server.py   # Tests for webhook handlers and prompt
    └── test_greet.py    # Original greeting test
```

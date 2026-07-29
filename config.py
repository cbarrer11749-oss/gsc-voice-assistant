import os

from dotenv import load_dotenv

load_dotenv()

VAPI_API_KEY = os.environ["VAPI_API_KEY"]
VAPI_PHONE_NUMBER_ID = os.getenv("VAPI_PHONE_NUMBER_ID", "")

COMPANY_NAME = os.getenv("COMPANY_NAME", "Generator Solutions Co.")
FRONT_DESK_EXT = os.getenv("FRONT_DESK_EXT", "101")
INSTALLATION_EXT = os.getenv("INSTALLATION_EXT", "102")
PERMITTING_EXT = os.getenv("PERMITTING_EXT", "103")
SERVICE_EXT = os.getenv("SERVICE_EXT", "104")
ACCOUNTING_EXT = os.getenv("ACCOUNTING_EXT", "105")
SERVICE_AREA = os.getenv(
    "SERVICE_AREA",
    "Miami-Dade County (Miami, Coral Gables, Hialeah, Doral, Homestead, Kendall); "
    "Broward County (Fort Lauderdale, Hollywood, Pembroke Pines, Miramar)",
)

DEPARTMENTS = {
    "front_desk": {"name": "Front Desk / Sales", "extension": FRONT_DESK_EXT},
    "installation": {"name": "Installation", "extension": INSTALLATION_EXT},
    "permitting": {"name": "Permitting & Drawings", "extension": PERMITTING_EXT},
    "service": {"name": "Service", "extension": SERVICE_EXT},
    "accounting": {"name": "Accounting", "extension": ACCOUNTING_EXT},
}

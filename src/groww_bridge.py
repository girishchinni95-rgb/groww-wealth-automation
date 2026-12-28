"""
Local Official Groww Trading API Bridge (SEBI-compliant local execution).

Security & Reality:
  - Runs ONLY on your own computer (http://127.0.0.1:8765).
  - Keeps your Groww API Key / Secret ONLY inside your local .env file — NEVER on GitHub.
  - Uses the official Groww Python SDK (`pip install growwapi`).
  - Defaults to GROWW_DRY_RUN=true so you verify exact orders before risking real money.
  - Per SEBI Retail Algo Framework (effective 1 Apr 2026), register your static IP in
    the Groww API Keys dashboard and complete daily 2FA login.

Start locally:
    pip install growwapi python-dotenv
    cp .env.example .env   # add your own Groww API credentials
    python3 src/groww_bridge.py
"""

from __future__ import annotations

import json
import os
import time
import uuid
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any

# Lightweight .env loader (works even without python-dotenv installed)
ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
if ENV_PATH.exists():
    for raw_line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

try:
    from growwapi import GrowwAPI  # type: ignore
    HAS_SDK = True
except ImportError:
    GrowwAPI = None
    HAS_SDK = False

ALLOWED_ORIGINS = {
    "http://127.0.0.1:8765",
    "http://localhost:8765",
    "http://127.0.0.1:8000",
    "http://localhost:8000",
    "https://girishchinni95-rgb.github.io",
}

HOST = os.environ.get("BRIDGE_HOST", "127.0.0.1")
PORT = int(os.environ.get("BRIDGE_PORT", "8765"))
DRY_RUN = os.environ.get("GROWW_DRY_RUN", "true").strip().lower() != "false"
MAX_ORDER_VALUE = float(os.environ.get("MAX_ORDER_VALUE_INR", "25000"))
MAX_DAILY_ORDERS = int(os.environ.get("MAX_DAILY_ORDERS", "10"))

_ORDER_COUNT_DAY = ""
_ORDER_COUNT = 0
_GROWW_CLIENT: Any = None
_GROWW_INIT_ERR = ""


def _init_groww() -> tuple[Any, str]:
    global _GROWW_CLIENT, _GROWW_INIT_ERR
    if _GROWW_CLIENT is not None:
        return _GROWW_CLIENT, ""
    if not HAS_SDK:
        _GROWW_INIT_ERR = "growwapi SDK not installed (run: pip install growwapi)"
        return None, _GROWW_INIT_ERR

    access_token = os.environ.get("GROWW_ACCESS_TOKEN", "").strip()
    api_key = os.environ.get("GROWW_API_KEY", "").strip()
    api_secret = os.environ.get("GROWW_API_SECRET", "").strip()

    try:
        if not access_token and api_key and api_secret and "your_groww_" not in api_key:
            access_token = GrowwAPI.get_access_token(api_key=api_key, secret=api_secret)
        if not access_token:
            _GROWW_INIT_ERR = "No Groww credentials in .env (add GROWW_API_KEY + GROWW_API_SECRET or GROWW_ACCESS_TOKEN)"
            return None, _GROWW_INIT_ERR
        _GROWW_CLIENT = GrowwAPI(access_token)
        _GROWW_INIT_ERR = ""
        return _GROWW_CLIENT, ""
    except Exception as exc:
        _GROWW_INIT_ERR = f"Groww login failed: {exc}"
        return None, _GROWW_INIT_ERR


def _check_daily_cap() -> tuple[bool, str]:
    global _ORDER_COUNT_DAY, _ORDER_COUNT
    today = time.strftime("%Y-%m-%d")
    if _ORDER_COUNT_DAY != today:
        _ORDER_COUNT_DAY = today
        _ORDER_COUNT = 0
    if _ORDER_COUNT >= MAX_DAILY_ORDERS:
        return False, f"Daily safety cap reached ({MAX_DAILY_ORDERS} orders/day)."
    return True, ""


def _clean_symbol(sym: str) -> str:
    return sym.strip().upper().replace(".NS", "").replace(".BO", "")


def _ref_id(prefix: str = "WP") -> str:
    return f"{prefix}-{uuid.uuid4().hex[:12]}"


class BridgeHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt: str, *args: Any) -> None:
        print(f"[groww-bridge] {fmt % args}", flush=True)

    def _cors_headers(self) -> None:
        origin = self.headers.get("Origin", "")
        if origin in ALLOWED_ORIGINS or origin.startswith("http://localhost:") or origin.startswith("http://127.0.0.1:"):
            self.send_header("Access-Control-Allow-Origin", origin)
        else:
            self.send_header("Access-Control-Allow-Origin", "https://girishchinni95-rgb.github.io")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Private-Network", "true")

    def _send_json(self, code: int, obj: dict[str, Any]) -> None:
        raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self._cors_headers()
        self.end_headers()
        self.wfile.write(raw)

    def _read_json(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0 or length > 65536:
            return {}
        try:
            return json.loads(self.rfile.read(length).decode("utf-8"))
        except Exception:
            return {}

    def do_OPTIONS(self) -> None:  # noqa: N802
        self.send_response(204)
        self._cors_headers()
        self.end_headers()

    def do_GET(self) -> None:  # noqa: N802
        path = self.path.split("?", 1)[0]
        if path == "/status":
            client, err = _init_groww()
            self._send_json(200, {
                "bridge_online": True,
                "sdk_installed": HAS_SDK,
                "groww_connected": client is not None,
                "dry_run": DRY_RUN,
                "max_order_value_inr": MAX_ORDER_VALUE,
                "max_daily_orders": MAX_DAILY_ORDERS,
                "orders_sent_today": _ORDER_COUNT,
                "error": err,
            })
            return

        if path == "/orders":
            client, err = _init_groww()
            if not client:
                self._send_json(503, {"ok": False, "error": err or "Groww not connected"})
                return
            try:
                resp = client.get_order_list(segment=client.SEGMENT_CASH, page=0, page_size=50)
                self._send_json(200, {"ok": True, "data": resp})
            except Exception as exc:
                self._send_json(500, {"ok": False, "error": str(exc)})
            return

        if path == "/portfolio":
            client, err = _init_groww()
            if not client:
                self._send_json(503, {"ok": False, "error": err or "Groww not connected"})
                return
            try:
                holdings = client.get_holdings_for_user() if hasattr(client, "get_holdings_for_user") else {}
                positions = client.get_positions_for_user() if hasattr(client, "get_positions_for_user") else {}
                self._send_json(200, {"ok": True, "holdings": holdings, "positions": positions})
            except Exception as exc:
                self._send_json(500, {"ok": False, "error": str(exc)})
            return

        self._send_json(404, {"ok": False, "error": f"Unknown endpoint: {path}"})

    def do_POST(self) -> None:  # noqa: N802
        global _ORDER_COUNT
        path = self.path.split("?", 1)[0]
        body = self._read_json()

        if path == "/order":
            symbol = _clean_symbol(str(body.get("symbol", "")))
            side = str(body.get("side", "")).upper()
            product = str(body.get("product", "MIS")).upper()  # MIS = Intraday, CNC = Delivery
            order_type = str(body.get("order_type", "LIMIT")).upper()  # LIMIT, MARKET, SL, SL_M
            qty = int(body.get("quantity", 0) or 0)
            price = body.get("price")
            trigger_price = body.get("trigger_price")
            est_ltp = float(body.get("est_ltp") or price or trigger_price or 0)

            if not symbol or side not in ("BUY", "SELL") or qty <= 0:
                self._send_json(400, {"ok": False, "error": "Invalid symbol, side (BUY/SELL), or quantity."})
                return
            if product not in ("MIS", "CNC"):
                self._send_json(400, {"ok": False, "error": "Product must be MIS (Intraday) or CNC (Delivery)."})
                return
            if order_type not in ("LIMIT", "MARKET", "SL", "SL_M"):
                self._send_json(400, {"ok": False, "error": "Order type must be LIMIT, MARKET, SL, or SL_M."})
                return

            est_value = est_ltp * qty
            if est_value > MAX_ORDER_VALUE:
                self._send_json(400, {
                    "ok": False,
                    "error": f"Order value ₹{est_value:,.0f} exceeds safety cap ₹{MAX_ORDER_VALUE:,.0f} (adjust MAX_ORDER_VALUE_INR in .env).",
                })
                return

            ok_cap, cap_err = _check_daily_cap()
            if not ok_cap:
                self._send_json(429, {"ok": False, "error": cap_err})
                return

            payload_preview = {
                "trading_symbol": symbol,
                "quantity": qty,
                "validity": "DAY",
                "exchange": "NSE",
                "segment": "CASH",
                "product": product,
                "order_type": order_type,
                "transaction_type": side,
                "price": float(price) if price not in (None, "", 0) and order_type in ("LIMIT", "SL") else None,
                "trigger_price": float(trigger_price) if trigger_price not in (None, "", 0) and order_type in ("SL", "SL_M") else None,
                "order_reference_id": _ref_id("WP"),
            }

            if DRY_RUN:
                self._send_json(200, {
                    "ok": True,
                    "dry_run": True,
                    "message": "DRY RUN verified! Set GROWW_DRY_RUN=false in .env to submit live to Groww.",
                    "payload": payload_preview,
                })
                return

            client, err = _init_groww()
            if not client:
                self._send_json(503, {"ok": False, "error": err})
                return

            try:
                kwargs: dict[str, Any] = {
                    "trading_symbol": symbol,
                    "quantity": qty,
                    "validity": client.VALIDITY_DAY,
                    "exchange": client.EXCHANGE_NSE,
                    "segment": client.SEGMENT_CASH,
                    "product": client.PRODUCT_MIS if product == "MIS" else client.PRODUCT_CNC,
                    "order_type": getattr(client, f"ORDER_TYPE_{'STOP_LOSS_MARKET' if order_type == 'SL_M' else 'STOP_LOSS' if order_type == 'SL' else order_type}"),
                    "transaction_type": client.TRANSACTION_TYPE_BUY if side == "BUY" else client.TRANSACTION_TYPE_SELL,
                    "order_reference_id": payload_preview["order_reference_id"],
                }
                if payload_preview["price"] is not None:
                    kwargs["price"] = payload_preview["price"]
                if payload_preview["trigger_price"] is not None:
                    kwargs["trigger_price"] = payload_preview["trigger_price"]
                resp = client.place_order(**kwargs)
                _ORDER_COUNT += 1
                self._send_json(200, {"ok": True, "dry_run": False, "response": resp, "payload": payload_preview})
            except Exception as exc:
                self._send_json(500, {"ok": False, "error": str(exc)})
            return

        if path == "/oco":
            # Attach Target + Stop-Loss bracket (OCO) to an open MIS intraday position
            symbol = _clean_symbol(str(body.get("symbol", "")))
            qty = int(body.get("quantity", 0) or 0)
            net_qty = int(body.get("net_position_quantity", qty) or qty)
            exit_side = str(body.get("exit_side", "SELL")).upper()
            target_price = body.get("target_price")
            sl_trigger = body.get("sl_trigger")

            if not symbol or qty <= 0 or not target_price or not sl_trigger:
                self._send_json(400, {"ok": False, "error": "symbol, quantity, target_price, and sl_trigger are required."})
                return

            preview = {
                "smart_order_type": "OCO",
                "reference_id": _ref_id("OCO"),
                "segment": "CASH",
                "trading_symbol": symbol,
                "quantity": qty,
                "net_position_quantity": net_qty,
                "product_type": "MIS",
                "exchange": "NSE",
                "duration": "DAY",
                "transaction_type": exit_side,
                "target": {"trigger_price": f"{float(target_price):.2f}", "order_type": "LIMIT", "price": f"{float(target_price):.2f}"},
                "stop_loss": {"trigger_price": f"{float(sl_trigger):.2f}", "order_type": "SL_M", "price": None},
            }

            if DRY_RUN:
                self._send_json(200, {
                    "ok": True,
                    "dry_run": True,
                    "message": "DRY RUN OCO (Target + Stop-Loss) verified! Set GROWW_DRY_RUN=false in .env to submit live.",
                    "payload": preview,
                })
                return

            client, err = _init_groww()
            if not client:
                self._send_json(503, {"ok": False, "error": err})
                return

            try:
                resp = client.create_smart_order(
                    smart_order_type=client.SMART_ORDER_TYPE_OCO,
                    reference_id=preview["reference_id"],
                    segment=client.SEGMENT_CASH,
                    trading_symbol=symbol,
                    quantity=qty,
                    net_position_quantity=net_qty,
                    product_type=client.PRODUCT_MIS,
                    exchange=client.EXCHANGE_NSE,
                    duration=client.VALIDITY_DAY,
                    transaction_type=client.TRANSACTION_TYPE_SELL if exit_side == "SELL" else client.TRANSACTION_TYPE_BUY,
                    target={"trigger_price": preview["target"]["trigger_price"], "order_type": client.ORDER_TYPE_LIMIT, "price": preview["target"]["price"]},
                    stop_loss={"trigger_price": preview["stop_loss"]["trigger_price"], "order_type": client.ORDER_TYPE_STOP_LOSS_MARKET, "price": None},
                )
                self._send_json(200, {"ok": True, "dry_run": False, "response": resp, "payload": preview})
            except Exception as exc:
                self._send_json(500, {"ok": False, "error": str(exc)})
            return

        self._send_json(404, {"ok": False, "error": f"Unknown endpoint: {path}"})


def main() -> None:
    server = HTTPServer((HOST, PORT), BridgeHandler)
    print(f"=== WealthPilot Official Groww Local Bridge ===")
    print(f"Listening on http://{HOST}:{PORT}")
    print(f"SDK Installed : {HAS_SDK}")
    print(f"DRY RUN Mode  : {DRY_RUN}  (safety lock — real orders require GROWW_DRY_RUN=false in .env)")
    print(f"Max Order Cap : ₹{MAX_ORDER_VALUE:,.0f} | Max Daily Orders: {MAX_DAILY_ORDERS}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nBridge stopped.")


if __name__ == "__main__":
    main()

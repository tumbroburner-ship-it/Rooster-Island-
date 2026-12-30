"""GPU layout audit gate."""

from __future__ import annotations

from .paths import AUDIT_GATE
from .yamlio import load_yaml


def load_audit() -> dict:
    if not AUDIT_GATE.exists():
        return {"status": "not_cleared", "reason": "audit file missing"}
    return load_yaml(AUDIT_GATE)


def audit_cleared() -> bool:
    data = load_audit()
    return str(data.get("status") or "").lower() in {"cleared", "clear", "ok"}


def require_audit_for_gpu_layout() -> None:
    if not audit_cleared():
        data = load_audit()
        raise SystemExit(
            "GPU integration of rigged layouts is blocked by the audit gate. "
            f"status={data.get('status')}. {data.get('reason') or ''}".strip()
        )

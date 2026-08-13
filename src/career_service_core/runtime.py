from __future__ import annotations

import uuid
from typing import Any

SCHEMA_VERSION = "1.0.0"


def op_contracts_core(data):
    required = data.get("required", ["module", "input"])
    document = data.get("document", {})
    missing = [name for name in required if name not in document]
    return {"valid": not missing, "missing": missing, "schema_version": SCHEMA_VERSION}
def op_runtime_core(data):
    return {"accepted": True, "correlation_id": data.get("correlation_id"), "keys": sorted(data)}


OPERATIONS = {
    "contracts-core": op_contracts_core,
    "runtime-core": op_runtime_core
}


def dispatch(envelope: dict[str, Any]) -> dict[str, Any]:
    module = envelope.get("module")
    if module not in OPERATIONS:
        raise ValueError(f"unknown module: {module}")
    run_id = str(envelope.get("run_id") or uuid.uuid4())
    output = OPERATIONS[module](envelope.get("input") or {})
    return {
        "schema_version": SCHEMA_VERSION,
        "run_id": run_id,
        "module": module,
        "output": output,
        "lineage": {"run_id": run_id, "module": module},
    }

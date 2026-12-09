"""Tool registry: the ONLY bridge between the agent and Part-2 services.
Every tool declares its schema; execution is wrapped with error handling."""
import json
import logging

from app.core.logging import setup_logging
setup_logging()
log = logging.getLogger("agent.tools")


TOOL_ERRORS = ("I couldn't complete that request just now — "
               "our team will follow up with you shortly.")


class ToolRegistry:
    def __init__(self, db, clinic_id: str):
        self.db = db
        self.clinic_id = clinic_id
        self._tools = {}

    def register(self, name: str, schema: dict, fn):
        self._tools[name] = {"schema": schema, "fn": fn}

    def schemas(self) -> list[dict]:
        return [t["schema"] for t in self._tools.values()]

    def names(self) -> list[str]:
        return list(self._tools.keys())

    def execute(self, name: str, arguments: dict) -> dict:
        """Returns {'ok': bool, 'data'/'error'} — never raises to the orchestrator."""
        if name not in self._tools:
            return {"ok": False, "error": f"unknown tool: {name}"}
        try:
            data = self._tools[name]["fn"](self.db, self.clinic_id, **arguments)
            return {"ok": True, "data": data}
        except Exception as e:
            log.warning("tool %s failed: %s", name, e)
            return {"ok": False, "error": str(e)[:200]}


def build_all_tools(db, clinic_id: str) -> ToolRegistry:
    from app.agent.tools import booking_tools, customer_tools, handoff_tools, info_tools, payment_tools
    reg = ToolRegistry(db, clinic_id)
    for registrar in (info_tools.register, booking_tools.register,
                      customer_tools.register, payment_tools.register,
                      handoff_tools.register):
        registrar(reg)
    return reg

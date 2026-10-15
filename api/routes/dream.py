"""
Dream & Sleep Mode API Endpoints
Provides endpoints for toggling cognitive sleep reflection, waking up, and querying reflection logs.
"""

from fastapi import APIRouter
from typing import Dict, Any, List

try:
    import back_end
except Exception:
    back_end = None

from ren.dream.daemon import DreamDaemon

router = APIRouter(prefix="/dream", tags=["Dream & Sleep Mode"])
dream_daemon = DreamDaemon()

_awake_state = True


def _get_awake() -> bool:
    if back_end is not None and hasattr(back_end, "awake"):
        return bool(back_end.awake)
    return _awake_state


def _set_awake(val: bool):
    global _awake_state
    _awake_state = val
    if back_end is not None and hasattr(back_end, "awake"):
        back_end.awake = val


@router.get("/status")
async def get_sleep_status() -> Dict[str, Any]:
    """Returns current awake / sleep state and reflection activity."""
    is_awake = _get_awake()
    return {
        "awake": is_awake,
        "state": "AWAKE" if is_awake else "SLEEPING",
        "logs": dream_daemon.get_logs()[:5]
    }


@router.post("/sleep")
async def enter_sleep() -> Dict[str, Any]:
    """Puts REN into Dream Mode reflection."""
    _set_awake(False)
    dream_daemon.log_action("MANUAL_SLEEP: Sleep mode triggered via mobile client.")
    return {
        "status": "sleeping",
        "message": "REN entered Dream Mode."
    }


@router.post("/wake")
async def wake_up() -> Dict[str, Any]:
    """Wakes up REN into active awareness."""
    _set_awake(True)
    dream_daemon.log_action("WAKE_UP: System restored to full awareness via mobile client.")
    return {
        "status": "awake",
        "message": "REN is awake and listening."
    }



@router.get("/logs")
async def get_reflection_logs() -> List[str]:
    """Retrieves structured reflection logs from the dream daemon."""
    return dream_daemon.get_logs()

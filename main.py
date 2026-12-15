"""Minimal GPS-only API for Waveshare SIM7600.

This module is intentionally stripped down to only query and return GNSS/GPS
information from the SIM7600 via AT commands.

Endpoints:
- GET /gps : Query SIM7600 GNSS info and return a parsed fix payload.
- GET /health : Basic liveness check.

The vendored pi7600 submodule hardcodes its serial device/baudrate (see
pi7600/pi7600/Globals.py: COM, BAUDRATE) rather than accepting them as
constructor arguments, so there are currently no SIM7600_PORT/SIM7600_BAUD
environment overrides -- the device path and baudrate must be changed in
that vendored module if different hardware wiring is needed.
"""

from __future__ import annotations

from fastapi import FastAPI, HTTPException, Query

from pi7600 import SIM7600GPS


app = FastAPI(title="pi7600-gps", description="GPS-only API for SIM7600", version="1.0.0")

gps = SIM7600GPS()


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/gps")
async def get_gps(
    retries: int = Query(default=10, ge=1, le=30),
):
    try:
        fix = await gps.get_gps_position(retries=retries)
        if fix is False:
            raise HTTPException(status_code=502, detail="GPS session not running or no fix available")
        return {"raw": fix}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

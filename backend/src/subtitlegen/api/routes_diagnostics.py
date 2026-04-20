from __future__ import annotations

from fastapi import APIRouter, Request

from subtitlegen.api.schemas import DiagnosticsResponse
from subtitlegen.diagnostics.system_info import build_diagnostics


router = APIRouter(tags=["diagnostics"])


@router.get("/diagnostics", response_model=DiagnosticsResponse)
def diagnostics(request: Request) -> DiagnosticsResponse:
    return build_diagnostics(request.app.state.config, request.app.state.log_file)


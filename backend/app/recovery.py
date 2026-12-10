"""Recovery recommendation engine — advisory only; never overrides native fault response."""
from __future__ import annotations

from .protocol import (
    FAULT_HEARTBEAT_LOSS,
    FAULT_OVERTEMP,
    FAULT_VIBRATION,
    FAULT_NAMES,
    RecoveryRecommendation,
)


def rule_based_recommendation(fault_flags: int) -> RecoveryRecommendation:
    steps: list[str] = []
    requires_supervisor = False

    if fault_flags & FAULT_OVERTEMP:
        steps.extend(
            [
                "Verify cooling airflow and chillers for the joint thermal loop.",
                "Reduce duty cycle; confirm encoder temperature sensors.",
                "Clear OVERTEMP only after measured temperature is below limit.",
            ]
        )
        requires_supervisor = True
    if fault_flags & FAULT_VIBRATION:
        steps.extend(
            [
                "Inspect tool mounting bolts and end-effector balance.",
                "Check for bearing wear or collision residue on rails.",
                "Clear VIBRATION after RMS returns to normal operating band.",
            ]
        )
        requires_supervisor = True
    if fault_flags & FAULT_HEARTBEAT_LOSS:
        steps.extend(
            [
                "Inspect fieldbus / IPC heartbeat publisher on the QNX node.",
                "Confirm watchdog timer period and pulse delivery.",
                "Clear HEARTBEAT_LOSS after continuous heartbeats resume.",
            ]
        )
        requires_supervisor = True

    if not steps:
        steps = ["No active faults. System may return to IDLE after authorized reset."]

    steps.append(
        "Authorized supervisor reset required to unlatch simulated safe-stop "
        "(native path remains authoritative)."
    )

    names = [FAULT_NAMES[b] for b in FAULT_NAMES if fault_flags & b]
    return RecoveryRecommendation(
        fault_flags=fault_flags,
        steps=steps,
        requires_supervisor=requires_supervisor or bool(fault_flags),
        ai_generated=False,
        fallback_rule_based=True,
        caution=(
            f"Rule-based advisory for flags={names or ['none']}. "
            "AI advisor must never override the native fault response."
        ),
    )


def ai_recommendation(fault_flags: int, ai_available: bool) -> RecoveryRecommendation:
    """Offline-safe AI wrapper: falls back to rules when AI service is down."""
    base = rule_based_recommendation(fault_flags)
    if not ai_available:
        base.ai_generated = False
        base.fallback_rule_based = True
        base.caution = (
            "AI service unavailable — using offline rule-based fallback. "
            "Native QNX fault response is unaffected and remains authoritative."
        )
        return base

    # Local "advisor" enrichment without external spend ($0 budget)
    enriched = list(base.steps)
    enriched.insert(
        0,
        "AI advisor (local heuristic): prioritize personnel clearance of the cell "
        "before any reset sequence.",
    )
    return RecoveryRecommendation(
        fault_flags=fault_flags,
        steps=enriched,
        requires_supervisor=base.requires_supervisor,
        ai_generated=True,
        fallback_rule_based=False,
        caution=base.caution,
    )

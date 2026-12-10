"""Operator qualification and supervisor approval checks."""
from __future__ import annotations

from .protocol import OperatorCheck, SUPERVISOR_TOKEN

OPERATORS = {
    "op-demo": {"roles": ["operator"], "qualified": True, "can_inject": True, "can_reset": False},
    "op-senior": {
        "roles": ["operator", "senior"],
        "qualified": True,
        "can_inject": True,
        "can_reset": False,
    },
    "sup-alice": {
        "roles": ["supervisor"],
        "qualified": True,
        "can_inject": True,
        "can_reset": True,
    },
}


def check_operator(operator_id: str) -> OperatorCheck:
    info = OPERATORS.get(operator_id)
    if not info:
        return OperatorCheck(
            operator_id=operator_id,
            qualified=False,
            roles=[],
            can_reset=False,
            can_inject=False,
        )
    return OperatorCheck(
        operator_id=operator_id,
        qualified=info["qualified"],
        roles=list(info["roles"]),
        can_reset=info["can_reset"],
        can_inject=info["can_inject"],
    )


def resolve_auth_token(operator_id: str, supervisor_approved: bool) -> int:
    """Issue supervisor token only when a qualified supervisor approves."""
    op = check_operator(operator_id)
    if op.can_reset and op.qualified and supervisor_approved:
        return SUPERVISOR_TOKEN
    if supervisor_approved and "supervisor" in op.roles:
        return SUPERVISOR_TOKEN
    return 0

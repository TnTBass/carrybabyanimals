"""Shared player-facing style rules for public release notes."""
import re


DEVELOPMENT_LOG_PATTERNS = [
    (re.compile(r"\bTasks?\s+\d+(?:[–-]\d+)?:", re.IGNORECASE), "task-numbered implementation log"),
    (re.compile(r"\b[A-Za-z0-9_]+Mixin\b"), "mixin implementation detail"),
    (re.compile(r"\bSTREAM_CODEC\b"), "network implementation detail"),
    (re.compile(r"\bPayload\b"), "network implementation detail"),
    (re.compile(r"\bServerPlayNetworking\b"), "network implementation detail"),
    (re.compile(r"\bClientPlayNetworking\b"), "network implementation detail"),
    (re.compile(r"\bcapability-gated\b", re.IGNORECASE), "network implementation detail"),
    (re.compile(r"\bTAIL inject\b", re.IGNORECASE), "mixin injection detail"),
    (re.compile(r"\bentrypoint\b", re.IGNORECASE), "loader implementation detail"),
    (re.compile(r"\bdrafted at\b", re.IGNORECASE), "document workflow note"),
    (re.compile(r"\bCodex-reviewed\b", re.IGNORECASE), "agent workflow note"),
    (re.compile(r"\bimplementation plan\b", re.IGNORECASE), "planning workflow note"),
    (re.compile(r"\bdocs/superpowers/"), "internal planning path"),
]


def style_error(lines, source):
    findings: list[str] = []
    for line_number, line in lines:
        for pattern, reason in DEVELOPMENT_LOG_PATTERNS:
            match = pattern.search(line)
            if match:
                findings.append(f"line {line_number}: {reason}: {match.group(0)}")

    if not findings:
        return None

    details = "\n".join(f"- {finding}" for finding in findings)
    return (
        f"{source} release notes must be written for players/server admins, not as a development log.\n"
        "Describe visible gameplay changes, admin/config impact, compatibility, and fixes.\n\n"
        f"Flagged development-log markers:\n{details}"
    )

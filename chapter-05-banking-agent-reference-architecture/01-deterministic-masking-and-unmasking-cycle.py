# Agentic AI in Banking, Chapter 5: Banking Agent Reference Architecture
# Section: Deterministic Masking and Unmasking Cycle
# Illustrative code: simplified to show a pattern, not production-ready.
# https://github.com/crazyaiml/agentic-ai-in-banking

# Deterministic session-scoped PII masking example
# This is a simplified architecture pattern, not production-ready cryptography.

import hmac
import hashlib
import re
import time
from dataclasses import dataclass
from typing import Dict, Tuple

@dataclass
class VaultRecord:
    raw_value: str
    pii_type: str
    created_at: float
    expires_at: float

class SessionPIIVault:
    def __init__(self, session_id: str, session_secret: bytes, ttl_seconds: int = 1800):
        self.session_id = session_id
        self.session_secret = session_secret
        self.ttl_seconds = ttl_seconds
        self._vault: Dict[str, VaultRecord] = {}

    def _stable_token(self, raw_value: str, pii_type: str) -> str:
        normalized = raw_value.strip().lower().encode("utf-8")
        digest = hmac.new(self.session_secret, normalized, hashlib.sha256).hexdigest()[:12]
        return f"[{pii_type}_{digest}]"

    def mask(self, text: str) -> Tuple[str, Dict[str, str]]:
        patterns = {
            "EMAIL": r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+",
            "SSN": r"\b\d{3}-\d{2}-\d{4}\b",
            "CARD": r"\b(?:\d[ -]*?){13,16}\b",
        }

        replacements: Dict[str, str] = {}
        masked_text = text
        now = time.time()

        for pii_type, pattern in patterns.items():
            for match in re.findall(pattern, text):
                token = self._stable_token(match, pii_type)
                self._vault[token] = VaultRecord(
                    raw_value=match,
                    pii_type=pii_type,
                    created_at=now,
                    expires_at=now + self.ttl_seconds,
                )
                replacements[token] = pii_type
                masked_text = masked_text.replace(match, token)

        return masked_text, replacements

    def unmask(self, token: str, authorized_scope: set[str]) -> str:
        record = self._vault.get(token)
        if not record:
            raise ValueError("Unknown or expired PII token")

        if time.time() > record.expires_at:
            del self._vault[token]
            raise ValueError("PII token expired")

        if record.pii_type not in authorized_scope:
            raise PermissionError(f"Unauthorized unmask request for {record.pii_type}")

        return record.raw_value

# Example usage
vault = SessionPIIVault(
    session_id="session-123",
    session_secret=b"session-scoped-secret-from-hsm-or-kms",
)

raw_prompt = "Customer john.doe@example.com says SSN is 123-45-6789 and card is 4111 1111 1111 1111."
masked_prompt, tokens = vault.mask(raw_prompt)

print(masked_prompt)
# Customer [EMAIL_ab12...] says SSN is [SSN_cd34...] and card is [CARD_ef56...].

# Only a trusted deterministic service with approved scope can rehydrate.
# vault.unmask("[SSN_cd34...]", authorized_scope={"SSN"})

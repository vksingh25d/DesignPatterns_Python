"""Anti-Corruption Layer.

Intent: isolate a clean domain model from a legacy or third-party model by translating between
them in a dedicated layer, so foreign concepts, naming and quirks never leak into the domain.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Any, ClassVar


class LegacyCrm:
    """Third-party system with its own vocabulary and data conventions."""

    def fetch_cust(self, cust_no: str) -> dict[str, Any]:
        return {
            "CUST_NO": cust_no,
            "NM_FIRST": "ALICE",
            "NM_LAST": "SMITH",
            "STAT_CD": "A",
            "CRED_LMT_CENTS": "250000",
            "DOB": "19900215",
        }


@dataclass(frozen=True)
class Customer:
    """Our domain model."""

    id: str
    full_name: str
    active: bool
    credit_limit: Decimal
    birth_date: date


class CustomerTranslator:
    STATUS: ClassVar[dict[str, bool]] = {"A": True, "I": False, "S": False}

    def to_domain(self, raw: dict[str, Any]) -> Customer:
        return Customer(
            id=str(raw["CUST_NO"]).lstrip("0"),
            full_name=f"{raw['NM_FIRST']} {raw['NM_LAST']}".title(),
            active=self.STATUS.get(raw["STAT_CD"], False),
            credit_limit=Decimal(raw["CRED_LMT_CENTS"]) / 100,
            birth_date=date(int(raw["DOB"][:4]), int(raw["DOB"][4:6]), int(raw["DOB"][6:])),
        )


class CustomerGateway:
    """The ACL facade the domain talks to."""

    def __init__(self, crm: LegacyCrm, translator: CustomerTranslator | None = None) -> None:
        self._crm = crm
        self._translator = translator or CustomerTranslator()

    def get(self, customer_id: str) -> Customer:
        return self._translator.to_domain(self._crm.fetch_cust(customer_id.zfill(8)))


def demo() -> list[str]:
    raw = LegacyCrm().fetch_cust("00000042")
    customer = CustomerGateway(LegacyCrm()).get("42")
    return [f"legacy record: {raw}", f"domain object: {customer}"]

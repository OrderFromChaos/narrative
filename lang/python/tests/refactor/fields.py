"""The credit notes of an invoice."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CreditNote:
    # the invoice that this credit note was issued for
    credit_for: int
    amount: int  # the amount in cents of the currency of the invoice
    label: str = 'a { b'


def creditedInvoice(note: CreditNote) -> int:
    return note.credit_for


def describe(note: CreditNote) -> str:
    return f'{note.label}: {note.amount}'


def build() -> CreditNote:
    return CreditNote(credit_for=12, amount=300)


from typing import Literal
from pydantic import BaseModel, Field


FieldStatus = Literal[
    "extracted",
    "missing",
    "illegible"
]


class InvoiceField(BaseModel):
    value: str | None = None
    status: FieldStatus
    evidence: str | None = None
    confidence: float | None = None


class InvoiceLineItem(BaseModel):
    description: InvoiceField
    quantity: InvoiceField
    unit_price: InvoiceField
    discount: InvoiceField
    tax_rate: InvoiceField
    tax_amount: InvoiceField
    subtotal: InvoiceField


class Invoice(BaseModel):
    invoice_number: InvoiceField
    issue_date: InvoiceField
    due_date: InvoiceField

    supplier_name: InvoiceField
    supplier_tax_id: InvoiceField

    customer_name: InvoiceField
    customer_tax_id: InvoiceField

    currency: InvoiceField

    subtotal: InvoiceField
    total_discount: InvoiceField
    tax_amount: InvoiceField
    total: InvoiceField

    line_items: list[InvoiceLineItem] = Field(
        default_factory=list
    )

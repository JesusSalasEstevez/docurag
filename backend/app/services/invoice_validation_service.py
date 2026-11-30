
import re

from app.models.invoice import Invoice


class InvoiceValidationService:

    @staticmethod
    def normalize(text: str) -> str:
        text = text.lower()
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    def validate(
        self,
        invoice: Invoice,
        ocr_text: str
    ) -> Invoice:

        normalized_ocr = self.normalize(ocr_text)

        def validate_field(field):
            if field.status == "extracted":
                if not field.value or not field.evidence:
                    field.value = None
                    field.status = "illegible"
                    field.confidence = None
                    return

                evidence = self.normalize(field.evidence)

                if evidence not in normalized_ocr:
                    field.value = None
                    field.status = "illegible"
                    field.confidence = None

            elif field.status in ("missing", "illegible"):
                field.value = None
                field.evidence = None
                field.confidence = None

        # Campos generales.
        for field_name in invoice.model_fields:
            field = getattr(invoice, field_name)

            if isinstance(field, list):
                continue

            validate_field(field)

        # Líneas de factura.
        for item in invoice.line_items:
            for field_name in item.model_fields:
                validate_field(
                    getattr(item, field_name)
                )

        return invoice

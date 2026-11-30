
from app.services.invoice_ocr_service import InvoiceOCRService
from app.services.invoice_extraction_service import InvoiceExtractionService
from app.services.invoice_validation_service import InvoiceValidationService


class InvoiceReaderService:

    def __init__(
        self,
        ocr_service: InvoiceOCRService,
        extraction_service: InvoiceExtractionService,
        validation_service: InvoiceValidationService
    ):
        self._ocr_service = ocr_service
        self._extraction_service = extraction_service
        self._validation_service = validation_service

    def process(self, image_path: str):

        # 1. Extraer texto de la imagen.
        ocr_result = self._ocr_service.extract(image_path)

        # 2. Interpretar el texto y estructurar los datos.
        invoice = self._extraction_service.extract(
            ocr_result.text
        )

        return {
            "invoice": invoice,
            "ocr_result": ocr_result
        }

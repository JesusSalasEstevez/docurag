
from dataclasses import dataclass
from pathlib import Path

from PIL import Image
import pytesseract


@dataclass
class OCRResult:
    text: str


class InvoiceOCRService:

    def __init__(self, language: str = "spa"):
        self._language = language

    def extract(self, image_path: str) -> OCRResult:
        path = Path(image_path)

        if not path.exists():
            raise FileNotFoundError(
                f"Invoice image not found: {image_path}"
            )

        try:
            with Image.open(path) as image:
                image = image.convert("RGB")

                text = pytesseract.image_to_string(
                    image,
                    lang=self._language,
                    config="--psm 6"
                )

        except Exception as error:
            raise RuntimeError(
                f"Error processing invoice image: {error}"
            ) from error

        if not text.strip():
            raise ValueError(
                f"No text could be extracted from image: {image_path}"
            )

        return OCRResult(text=text)

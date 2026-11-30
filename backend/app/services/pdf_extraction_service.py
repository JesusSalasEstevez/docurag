
from pathlib import Path

import pymupdf

from app.models.document import (
    ExtractedDocument,
    ExtractedPage,
    ExtractedElement,
)


class PDFExtractionService:

    def extract(self, file_path: Path) -> ExtractedDocument:

        if not file_path.exists():
            raise FileNotFoundError(file_path)

        if file_path.suffix.lower() != ".pdf":
            raise ValueError("Only PDF files are supported.")

        pages = []

        with pymupdf.open(file_path) as pdf:

            for index, page in enumerate(pdf):

                page_number = index + 1
                elements = self._extract_elements(
                    page,
                    page_number,
                )

                text = "\n".join(
                    element.text for element in elements
                ).strip()

                if text:
                    pages.append(
                        ExtractedPage(
                            page_number=page_number,
                            text=text,
                            elements=elements,
                        )
                    )

        if not pages:
            raise ValueError(
                "No extractable text found in PDF."
            )

        return ExtractedDocument(
            document_id=file_path.stem,
            filename=file_path.name,
            pages=pages,
        )


    @staticmethod
    def _extract_elements(
        page: pymupdf.Page,
        page_number: int,
    ) -> list[ExtractedElement]:

        elements = []
        page_dict = page.get_text("dict")

        for block in page_dict["blocks"]:

            if "lines" not in block:
                continue

            lines = []
            spans = []

            for line in block["lines"]:
                line_spans = line["spans"]

                line_text = "".join(
                    span["text"] for span in line_spans
                ).strip()

                if line_text:
                    lines.append(line_text)
                    spans.extend(line_spans)

            if not lines or not spans:
                continue

            text = "\n".join(lines)

            representative_span = max(
                spans,
                key=lambda span: span["size"],
            )

            elements.append(
                ExtractedElement(
                    text=text,
                    page_number=page_number,
                    font_size=representative_span["size"],
                    font_name=representative_span["font"],
                    bbox=tuple(block["bbox"]),
                )
            )

        return elements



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

            title = self._extract_title(pdf, file_path)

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
            title=title,
            pages=pages,
        )

    @staticmethod
    def _extract_title(
        pdf: pymupdf.Document,
        file_path: Path,
    ) -> str:
        """
        Resolve the document's key name, used to give every chunk
        context about which product/document it belongs to.

        Priority: PDF metadata title, then the largest-font text on
        the first page, then the file name.
        """

        metadata_title = (pdf.metadata or {}).get("title", "").strip()

        if metadata_title:
            return metadata_title

        if len(pdf) > 0:
            spans = [
                span
                for block in pdf[0].get_text("dict")["blocks"]
                for line in block.get("lines", [])
                for span in line["spans"]
                if span["text"].strip()
            ]

            if spans:
                max_size = max(span["size"] for span in spans)

                title = " ".join(
                    span["text"].strip()
                    for span in spans
                    if abs(span["size"] - max_size) < 0.5
                )

                title = " ".join(title.split())

                if 3 <= len(title) <= 200:
                    return title

        return file_path.stem.replace("_", " ").replace("-", " ")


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


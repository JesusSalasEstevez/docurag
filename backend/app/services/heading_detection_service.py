
import re

from app.models.document import ExtractedDocument, ExtractedElement


class HeadingDetectionService:

    NUMBERED_HEADING = re.compile(
        r"^\s*(?:\d+(?:\.\d+)*\.?[\s]+|"
        r"(?:CAP[IÍ]TULO|SECCI[ÓO]N|ANEXO)\s+\w+)",
        re.IGNORECASE,
    )

    def detect(
        self,
        document: ExtractedDocument,
    ) -> list[tuple[int, str | None, str]]:

        elements = [
            element
            for page in document.pages
            for element in page.elements
        ]

        if not elements:
            return []

        typical_font_size = self._get_typical_font_size(
            elements
        )

        current_section = None
        detected = []

        for element in elements:

            text = element.text.strip()

            if self._is_heading(
                element,
                typical_font_size,
            ):
                current_section = text
                continue

            detected.append(
                (
                    element.page_number,
                    current_section,
                    text,
                )
            )

        return detected

    def _is_heading(
        self,
        element: ExtractedElement,
        typical_font_size: float,
    ) -> bool:

        text = element.text.strip()

        if not text or len(text) > 150:
            return False

        # Numbered headings.
        if self.NUMBERED_HEADING.match(text):
            return True

        # Headings with noticeably larger font.
        if element.font_size >= typical_font_size * 1.25:
            return True

        # Short uppercase headings.
        if (
            len(text) <= 80
            and text.isupper()
            and any(character.isalpha() for character in text)
        ):
            return True

        return False

    @staticmethod
    def _get_typical_font_size(
        elements: list[ExtractedElement],
    ) -> float:

        sizes = sorted(
            element.font_size for element in elements
        )

        return sizes[len(sizes) // 2]

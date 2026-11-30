
from dataclasses import dataclass


@dataclass(frozen=True)
class ExtractedElement:
    text: str
    page_number: int
    font_size: float
    font_name: str
    bbox: tuple[float, float, float, float]


@dataclass(frozen=True)
class ExtractedPage:
    page_number: int
    text: str
    elements: list[ExtractedElement]


@dataclass(frozen=True)
class ExtractedDocument:
    document_id: str
    filename: str
    title: str
    pages: list[ExtractedPage]

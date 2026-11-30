
import hashlib
import os

from pathlib import Path

from app.dependencies import initialize_services


INVOICES_DIR = Path(
    os.getenv("INVOICES_DIR", "/app/invoices")
)


def calculate_file_hash(file_path: Path) -> str:
    """Calculate SHA-256 hash of an invoice image."""

    sha256 = hashlib.sha256()

    with file_path.open("rb") as file:
        for chunk in iter(lambda: file.read(8192), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def ingest_invoices():

    print("Starting invoice ingestion...")

    # 1. Initialize application services
    services = initialize_services()

    invoice_reader = services["invoice_reader_service"]
    invoice_indexer = services["invoice_indexing_service"]
    vector_store = services["vector_store_repository"]

    # 2. Locate invoice images
    if not INVOICES_DIR.exists():
        raise FileNotFoundError(
            f"Invoice directory not found: {INVOICES_DIR}"
        )

    image_files = sorted(
        file
        for file in INVOICES_DIR.rglob("*")
        if file.is_file() and file.suffix.lower() == ".png"
    )

    if not image_files:
        raise RuntimeError(
            f"No invoice images found in: {INVOICES_DIR}"
        )

    print(f"Found {len(image_files)} invoice images.")

    processed = 0
    skipped = 0
    failed = 0

    # 3. Process each invoice
    for image_path in image_files:

        # The content hash is used as a stable invoice ID, so
        # re-running the ingestion does not duplicate invoices.
        invoice_id = calculate_file_hash(image_path)

        if vector_store.exists(f"invoice:{invoice_id}:chunk:0"):
            print(f"Skipping (already indexed): {image_path.name}")
            skipped += 1
            continue

        try:
            print(f"Processing: {image_path.name}")

            # 3.1 OCR + LLM extraction + validation
            result = invoice_reader.process(str(image_path))

            # 3.2 Index invoice in ChromaDB
            invoice_indexer.index_invoice(
                invoice_id=invoice_id,
                filename=image_path.name,
                invoice=result["invoice"],
                ocr_text=result["ocr_result"].text,
            )

            print(f"Successfully processed and indexed: {image_path.name}")
            processed += 1

        except Exception as error:
            print(f"Failed to process {image_path.name}: {error}")
            failed += 1

    print("\nInvoice ingestion finished.")
    print(f"Processed and indexed: {processed}")
    print(f"Skipped: {skipped}")
    print(f"Failed: {failed}")


if __name__ == "__main__":
    ingest_invoices()

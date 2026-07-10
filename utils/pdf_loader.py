import hashlib
from pathlib import Path

import fitz


class PDFLoader:

    def __init__(self, pdf_path):

        self.pdf_path = Path(pdf_path)

        # -----------------------------
        # Validation
        # -----------------------------

        if not self.pdf_path.exists():

            raise FileNotFoundError(

                f"PDF not found : {self.pdf_path}"

            )

        if self.pdf_path.suffix.lower() != ".pdf":

            raise ValueError(

                "Only PDF files are supported."

            )

    # -----------------------------
    # SHA256 Hash
    # -----------------------------

    def get_file_hash(self):

        sha256 = hashlib.sha256()

        with open(

            self.pdf_path,

            "rb"

        ) as file:

            while True:

                data = file.read(

                    1024 * 1024
                )

                if not data:
                    break

                sha256.update(data)

        return sha256.hexdigest()

    # -----------------------------
    # PDF Information
    # -----------------------------

    def get_pdf_info(self):

        with fitz.open(

            self.pdf_path

        ) as document:

            return {

                "file_name":
                    self.pdf_path.name,

                "total_pages":
                    len(document)

            }

    # -----------------------------
    # Page Wise Extraction
    # -----------------------------

    def extract_pages(self):

        with fitz.open(

            self.pdf_path

        ) as document:

            for page_number in range(

                len(document)

            ):

                page = document.load_page(

                    page_number

                )

                text = page.get_text(

                    "text"

                )

                # ---------------------------------
                # Future OCR Hook
                # ---------------------------------

                if not text.strip():

                    # OCR will be added here
                    continue

                yield {

                    "page":
                        page_number + 1,

                    "source_file":
                        self.pdf_path.name,

                    "text":
                        text

                }
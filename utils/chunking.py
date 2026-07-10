import re
from dataclasses import dataclass

from utils.config import *


@dataclass
class Chunk:

    text: str

    chunk_index: int


class Chunker:

    def __init__(self):

        pass

    # ----------------------------------------------------
    # Clean Text
    # ----------------------------------------------------

    def clean_text(

        self,

        text

    ):

        text = text.replace("\t", " ")

        text = re.sub(

            r" +",

            " ",

            text

        )

        text = re.sub(

            r"\n{3,}",

            "\n\n",

            text

        )

        return text.strip()

    # ----------------------------------------------------
    # Split Paragraphs
    # ----------------------------------------------------

    def split_paragraphs(

        self,

        text

    ):

        paragraphs = [

            para.strip()

            for para in text.split("\n\n")

            if para.strip()

        ]

        return paragraphs

    # ----------------------------------------------------
    # Split Large Paragraph
    # ----------------------------------------------------

    def split_large_paragraph(

        self,

        paragraph

    ):

        if len(paragraph) <= MAX_CHUNK_SIZE:

            return [paragraph]

        sentences = re.split(

            r'(?<=[.!?])\s+',

            paragraph

        )

        chunks = []

        current = ""

        for sentence in sentences:

            if len(current) + len(sentence)+1 <= MAX_CHUNK_SIZE:

                current += " " + sentence

            else:

                if current.strip():

                    chunks.append(

                        current.strip()

                    )

                current = sentence

        if current.strip():

            chunks.append(

                current.strip()

            )

        return chunks

    # ----------------------------------------------------
    # Merge Small Paragraphs
    # ----------------------------------------------------

    def merge_small_paragraphs(

        self,

        paragraphs

    ):

        merged = []

        current = ""

        for para in paragraphs:

            if len(current) + len(para)+2 <= MAX_CHUNK_SIZE:

                current += "\n\n" + para

            else:

                if current.strip():

                    merged.append(

                        current.strip()

                    )

                current = para

        if current.strip():

            merged.append(

                current.strip()

            )

        return merged

    # ----------------------------------------------------
    # Add Overlap
    # ----------------------------------------------------

    def add_overlap(

        self,

        chunks

    ):

        if OVERLAP_SENTENCES == 0:

            return chunks

        overlapped = []

        for i, chunk in enumerate(chunks):

            if i == 0:

                overlapped.append(chunk)

                continue

            previous = chunks[i - 1]

            previous_sentences = re.split(

                r'(?<=[.!?])\s+',

                previous

            )

            overlap = " ".join(

                previous_sentences[-OVERLAP_SENTENCES:]

            )

            overlapped.append(

                overlap + "\n\n" + chunk

            )

        return overlapped

    # ----------------------------------------------------
    # Link Chunks
    # ----------------------------------------------------

    def link_chunks(

        self,

        chunks

    ):

        linked_chunks = []

        total = len(chunks)

        for index, chunk in enumerate(chunks):

            linked_chunks.append(

                Chunk(

                    text=chunk,

                    chunk_index=index,
                )

            )

        return linked_chunks

    # ----------------------------------------------------
    # Complete Pipeline
    # ----------------------------------------------------

    def create_chunks(

        self,

        text

    ):

        text = self.clean_text(

            text

        )

        paragraphs = self.split_paragraphs(

            text

        )

        processed = []

        for para in paragraphs:

            processed.extend(

                self.split_large_paragraph(

                    para

                )

            )

        merged = self.merge_small_paragraphs(

            processed

        )

        overlapped = self.add_overlap(

            merged

        )

        return self.link_chunks(

            overlapped

        )
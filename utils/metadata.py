import uuid
from datetime import datetime


class MetadataManager:
    # ----------------------------------------------------
    # Generate Document ID
    # ----------------------------------------------------

    def generate_document_id(self):

        return str(

            uuid.uuid4()

        )

    # ----------------------------------------------------
    # Generate Chunk ID
    # ----------------------------------------------------

    def generate_chunk_id(self):

        return str(

            uuid.uuid4()

        )

    # ----------------------------------------------------
    # Upload Timestamp
    # ----------------------------------------------------

    def get_upload_time(self):

        return datetime.utcnow().replace(microsecond=0).isoformat() + "Z"

    # ----------------------------------------------------
    # Build Metadata
    # ----------------------------------------------------

    def build_metadata(

    self,

    document_id,

    chunk_id,

    file_hash,

    department,

    source_file,

    page,

    chunk

):

        return {

            "document_id":

                document_id,

            "chunk_id":

                chunk_id,

            "chunk_index":

                chunk.chunk_index,

            "department":

                department,

            "source_file":

                source_file,

            "page":

                page,

            "file_hash":

                file_hash,

            "upload_time":

                self.get_upload_time()

        }
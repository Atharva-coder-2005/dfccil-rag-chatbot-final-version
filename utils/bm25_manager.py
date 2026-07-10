import os
import pickle
import re

from rank_bm25 import BM25Okapi


class BM25Manager:

    def __init__(

        self,

        database_path="./database/bm25"

    ):

        self.database_path = database_path

        self.corpus_file = os.path.join(

            database_path,

            "corpus.pkl"

        )

        self.chunk_ids_file = os.path.join(

            database_path,

            "chunk_ids.pkl"

        )

        self.index_file = os.path.join(

            database_path,

            "bm25.pkl"

        )

        os.makedirs(

            database_path,

            exist_ok=True

        )

        self.corpus = []

        self.chunk_ids = []

        self.bm25 = None

        try:

            self.load()

        except Exception:

            self.corpus = []

            self.chunk_ids = []

            self.bm25 = None

    # ----------------------------------------------------
    # Tokenizer
    # ----------------------------------------------------

    def tokenize(

        self,

        text

    ):

        return re.findall(

            r"\w+",

            text.lower()

        )

    # ----------------------------------------------------
    # Load Existing Index
    # ----------------------------------------------------

    def load(self):

        if (

            os.path.exists(self.index_file)

            and

            os.path.exists(self.corpus_file)

            and

            os.path.exists(self.chunk_ids_file)

        ):

            with open(

                self.index_file,

                "rb"

            ) as f:

                self.bm25 = pickle.load(f)

            with open(

                self.corpus_file,

                "rb"

            ) as f:

                self.corpus = pickle.load(f)

            with open(

                self.chunk_ids_file,

                "rb"

            ) as f:

                self.chunk_ids = pickle.load(f)

    # ----------------------------------------------------
    # Save Index
    # ----------------------------------------------------

    def save(self):

        with open(

            self.index_file,

            "wb"

        ) as f:

            pickle.dump(

                self.bm25,

                f

            )

        with open(

            self.corpus_file,

            "wb"

        ) as f:

            pickle.dump(

                self.corpus,

                f

            )

        with open(

            self.chunk_ids_file,

            "wb"

        ) as f:

            pickle.dump(

                self.chunk_ids,

                f

            )

    # ----------------------------------------------------
    # Incremental Add
    # ----------------------------------------------------

    def add_documents(

        self,

        ids,

        documents

    ):
        assert len(ids) == len(documents)

        self.chunk_ids.extend(

            ids

        )

        self.corpus.extend(

            documents

        )

        tokenized = [

            self.tokenize(doc)

            for doc in self.corpus

        ]

        self.bm25 = BM25Okapi(

            tokenized

        )

        self.save()

    # ----------------------------------------------------
    # Search
    # ----------------------------------------------------

    def search(

        self,

        query,

        top_k=50

    ):

        if self.bm25 is None:

            return []

        scores = self.bm25.get_scores(

            self.tokenize(query)

        )

        ranked = [

            item

            for item in sorted(

                zip(

                    self.chunk_ids,

                    scores

                ),

                key=lambda x: x[1],

                reverse=True
            )

            if item[1] > 0
        ]

        return ranked[:top_k]
from pathlib import Path
import pickle

import faiss
import numpy as np

from app.core.config import settings


class VectorStoreService:

    def __init__(self):

        self.base_path = Path(
            settings.VECTOR_STORE_DIR
        )

        self.base_path.mkdir(

            parents=True,

            exist_ok=True

        )

    # --------------------------------------------------
    # Employee folder
    # --------------------------------------------------

    def _employee_folder(
        self,
        employee_id: str
    ):

        folder = self.base_path / employee_id

        folder.mkdir(

            parents=True,

            exist_ok=True

        )

        return folder

    # --------------------------------------------------
    # Paths
    # --------------------------------------------------

    def _index_path(
        self,
        employee_id
    ):

        return (

            self._employee_folder(employee_id)

            / "index.faiss"

        )

    def _metadata_path(
        self,
        employee_id
    ):

        return (

            self._employee_folder(employee_id)

            / "metadata.pkl"

        )

    # --------------------------------------------------
    # Create / Load Index
    # --------------------------------------------------

    def load_index(

        self,

        employee_id,

        dimension

    ):

        path = self._index_path(
            employee_id
        )

        if path.exists():

            return faiss.read_index(
                str(path)
            )

        return faiss.IndexFlatIP(
            dimension
        )

    # --------------------------------------------------
    # Metadata
    # --------------------------------------------------

    def load_metadata(

        self,

        employee_id

    ):

        path = self._metadata_path(
            employee_id
        )

        if path.exists():

            with open(

                path,

                "rb"

            ) as f:

                return pickle.load(f)

        return []

    # --------------------------------------------------
    # Save
    # --------------------------------------------------

    def save(

        self,

        employee_id,

        index,

        metadata

    ):

        faiss.write_index(

            index,

            str(

                self._index_path(
                    employee_id
                )

            )

        )

        with open(

            self._metadata_path(
                employee_id
            ),

            "wb"

        ) as f:

            pickle.dump(

                metadata,

                f

            )

    # --------------------------------------------------
    # Add Chunks
    # --------------------------------------------------

    def add_chunks(

        self,

        employee_id,

        embeddings,

        chunks,

        statement_id

    ):

        embeddings = np.asarray(

            embeddings,

            dtype=np.float32

        )

        dimension = embeddings.shape[1]

        index = self.load_index(

            employee_id,

            dimension

        )

        metadata = self.load_metadata(

            employee_id

        )

        index.add(

            embeddings

        )

        for i, chunk in enumerate(chunks):

            metadata.append(

                {

                    "statement_id": statement_id,

                    "chunk": chunk,

                    "chunk_index": i

                }

            )

        self.save(

            employee_id,

            index,

            metadata

        )

    # --------------------------------------------------
    # Search
    # --------------------------------------------------

    def search(

        self,

        employee_id,

        query_embedding,

        top_k=5

    ):

        if not self._index_path(employee_id).exists():

            return []

        index = self.load_index(

            employee_id,

            len(query_embedding)

        )

        metadata = self.load_metadata(

            employee_id

        )

        query = np.asarray(

            [query_embedding],

            dtype=np.float32

        )

        scores, indices = index.search(

            query,

            top_k

        )

        results = []

        for score, idx in zip(

            scores[0],

            indices[0]

        ):

            if idx == -1:

                continue

            results.append(

                {

                    "score": float(score),

                    "metadata": metadata[idx]

                }

            )

        return results
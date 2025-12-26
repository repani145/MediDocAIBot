import os
import chromadb
from django.conf import settings
from groq import Groq
from sentence_transformers import SentenceTransformer
import hashlib

from .utils.utils import DocumentTextExtractor

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

class RAGEngine:
    def __init__(
        self,
        collection_name="documents",
        chroma_path=settings.PERSIST_DIR,
        embedding_model_name="all-MiniLM-L6-v2",
        groq_model="llama-3.1-8b-instant",
        chunk_size=500,
        chunk_overlap=50,
    ):
        self.collection_name = collection_name
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.groq_model = groq_model

        # ---- Embedding Model (singleton) ----
        self.embed_model = SentenceTransformer(embedding_model_name)

        # ---- Chroma (Persistent) ----
        self.chroma_client = chromadb.PersistentClient(path=chroma_path)
        self.collection = self.chroma_client.get_or_create_collection(
            name=collection_name
        )

        # ---- Groq Client ----
        self.llm = Groq(api_key=GROQ_API_KEY)

    # ---------------------------
    # Chunking
    # ---------------------------
    def _chunk_text(self, text: str):
        chunks = []
        start = 0

        while start < len(text):
            end = start + self.chunk_size
            chunks.append(text[start:end])
            start = end - self.chunk_overlap

        return chunks

    # ---------------------------
    # Indexing (UploadedFile → Chroma)
    # ---------------------------
    def index_uploaded_file(self, uploaded_file):
        """
        Accepts Django UploadedFile
        Prevents duplicate indexing
        """
        print(f"📄 Indexing: {uploaded_file.name}")

        # ---- Create stable document ID ----
        uploaded_file.seek(0)
        file_hash = hashlib.sha256(uploaded_file.read()).hexdigest()
        uploaded_file.seek(0)

        doc_id = f"{uploaded_file.name}_{file_hash}"

        # ---- Check if already indexed ----
        existing = self.collection.get(
            where={"doc_id": doc_id},
            limit=1
        )

        if existing["ids"]:
            print("⏭️ Document already indexed. Skipping.")
            return

        # ---- Extract text ----
        extractor = DocumentTextExtractor(uploaded_file)
        text = extractor.extract_text()

        if not text.strip():
            print("⚠️ No text extracted")
            return

        # ---- Chunking ----
        chunks = self._chunk_text(text)

        # ---- Embeddings ----
        embeddings = self.embed_model.encode(chunks).tolist()

        # ---- Chunk IDs ----
        ids = [
            f"{doc_id}_chunk_{i}"
            for i in range(len(chunks))
        ]

        # ---- Store in Chroma ----
        self.collection.add(
            documents=chunks,
            embeddings=embeddings,
            ids=ids,
            metadatas=[
                {
                    "source": uploaded_file.name,
                    "doc_id": doc_id
                }
            ] * len(chunks),
        )

        print(f"✅ Indexed {len(chunks)} chunks")

    # def index_uploaded_file(self, uploaded_file):
    #     """
    #     Accepts Django UploadedFile
    #     """
    #     print(f"📄 Indexing: {uploaded_file.name}")

    #     extractor = DocumentTextExtractor(uploaded_file)
    #     text = extractor.extract_text()

    #     if not text or len(text.strip()) == 0:
    #         print("⚠️ No text extracted")
    #         return

    #     chunks = self._chunk_text(text)

    #     embeddings = self.embed_model.encode(chunks).tolist()
    #     ids = [
    #         f"{uploaded_file.name}_chunk_{i}"
    #         for i in range(len(chunks))
    #     ]

    #     self.collection.add(
    #         documents=chunks,
    #         embeddings=embeddings,
    #         ids=ids,
    #         metadatas=[
    #             {"source": uploaded_file.name}
    #         ] * len(chunks),
    #     )

    #     print(f"✅ Indexed {len(chunks)} chunks")

    # ---------------------------
    # Retrieval
    # ---------------------------
    def retrieve(self, query: str, top_k=3):
        query_embedding = self.embed_model.encode([query]).tolist()

        results = self.collection.query(
            query_embeddings=query_embedding,
            n_results=top_k,
        )

        return results["documents"][0]

    # ---------------------------
    # Ask Question (Groq)
    # ---------------------------
    def ask(self, query: str, top_k=3):
        context_chunks = self.retrieve(query, top_k)
        context = "\n\n".join(context_chunks)

        prompt = f"""
You are a helpful assistant.
Answer the question using ONLY the context below.

Context:
{context}

Question:
{query}

Answer:
"""

        response = self.llm.chat.completions.create(
            model=self.groq_model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            stream=True,
        )

        for chunk in response:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content




# import os
# import chromadb
# from llama_index.core import (
#     VectorStoreIndex,
#     Settings,
#     Document,
#     StorageContext
# )
# from llama_index.core.node_parser import SentenceSplitter
# from llama_index.vector_stores.chroma import ChromaVectorStore
# from llama_index.core.llms import ChatMessage

# from groq import Groq

# # ------------------ Local imports ------------------
# from embeddings.embedder import get_embedding_model
# from .utils import DocumentTextExtractor  # ✅ NEW
# from rag.qa_chain import get_llm
# # ---------------------------------------------------

# # ------------------ Groq Client ------------------
# client = Groq(
#     api_key="YOUR_GROQ_KEY"
# )
# # -------------------------------------------------


# MIN_TEXT_LENGTH = 20


# def build_prompt(context: str, question: str) -> str:
#     return f"""
# You are a medical document assistant.

# Use ONLY the provided context to answer the question.
# Do NOT assume, infer, or generate information that is not explicitly present in the context.

# Context:
# {context}

# Question:
# {question}

# Response Rules:
# - Respond in clear, simple, human-readable text suitable for direct display in a UI.
# - If the requested information IS FOUND:
#   - Clearly present the extracted information.
# - If the requested information is NOT FOUND:
#   - Respond with this exact sentence (and nothing else):

# "No relevant information was found in the uploaded medical report."

# - Do NOT include JSON, markdown, explanations, or system messages.
# - Do NOT mention the context, chunks, or extraction process.

# Answer:
# """.strip()


# class RagEngine:
#     def __init__(self, persist_dir="./chroma"):
#         self.persist_dir = persist_dir

#         # Embedding model
#         Settings.embed_model = get_embedding_model()

#         # Chroma client
#         self.client = chromadb.PersistentClient(path=self.persist_dir)

#     # --------------------------------------------------
#     # Utility
#     # --------------------------------------------------
#     def _get_clean_collection_name(self, name: str) -> str:
#         clean = name.replace(".", "_").replace(" ", "_").replace("-", "_")
#         clean = clean.replace("/", "_").replace("\\", "_")
#         clean = "".join(c for c in clean if c.isalnum() or c == "_")
#         return f"doc_{clean}"

#     # --------------------------------------------------
#     # INDEX CREATION
#     # --------------------------------------------------
#     def get_or_create_index(self, uploaded_file=None, file_path=None):
#         """
#         Create or load index.
#         Accepts either:
#         - uploaded_file (Django request.FILES['file'])
#         - file_path (absolute path)
#         """

#         if uploaded_file:
#             filename = uploaded_file.name
#         elif file_path:
#             filename = os.path.basename(file_path)
#         else:
#             raise ValueError("Either uploaded_file or file_path is required")

#         collection_name = self._get_clean_collection_name(filename)
#         print(f"[RagEngine] Collection: {collection_name}")

#         existing = [c.name for c in self.client.list_collections()]

#         # ---------------- LOAD EXISTING ----------------
#         if collection_name in existing:
#             print("[RagEngine] Loading existing index")

#             chroma_collection = self.client.get_collection(name=collection_name)
#             vector_store = ChromaVectorStore(chroma_collection=chroma_collection)

#             return VectorStoreIndex.from_vector_store(
#                 vector_store,
#                 embed_model=Settings.embed_model,
#             )

#         # ---------------- CREATE NEW ----------------
#         print("[RagEngine] Creating new index")

#         # 🔹 TEXT EXTRACTION (NEW)
#         extractor = (
#             DocumentTextExtractor(uploaded_file)
#             if uploaded_file
#             else DocumentTextExtractor.from_path(file_path)
#         )

#         text = extractor.extract_text()

#         if not text or len(text.strip()) < MIN_TEXT_LENGTH:
#             raise ValueError("Document contains insufficient readable text")

#         documents = [Document(text=text)]

#         # 🔹 Chunking
#         splitter = SentenceSplitter(
#             chunk_size=512,
#             chunk_overlap=50
#         )
#         nodes = splitter.get_nodes_from_documents(documents)
#         print(f"[RagEngine] Chunks created: {len(nodes)}")

#         # 🔹 Vector store
#         chroma_collection = self.client.get_or_create_collection(
#             name=collection_name
#         )
#         vector_store = ChromaVectorStore(
#             chroma_collection=chroma_collection
#         )

#         storage_context = StorageContext.from_defaults(
#             vector_store=vector_store
#         )

#         index = VectorStoreIndex(
#             nodes=nodes,
#             storage_context=storage_context,
#             embed_model=Settings.embed_model
#         )

#         return index

#     # --------------------------------------------------
#     # NON-STREAM QUERY
#     # --------------------------------------------------
#     def query(self, index, question: str):
#         retriever = index.as_retriever(similarity_top_k=2)
#         nodes = retriever.retrieve(question)

#         context = "\n\n".join(
#             node.get_content() for node in nodes
#         )

#         prompt = build_prompt(context, question)

#         llm = get_llm()
#         response = llm.stream_chat(
#             [ChatMessage(role="user", content=prompt)]
#         )

#         return response

#     # --------------------------------------------------
#     # STREAMING (Groq)
#     # --------------------------------------------------
#     def stream_medical_answer(self, index, question: str):
#         retriever = index.as_retriever(similarity_top_k=2)
#         nodes = retriever.retrieve(question)

#         context = "\n\n".join(
#             node.get_content() for node in nodes
#         )

#         prompt = build_prompt(context, question)

#         stream = client.chat.completions.create(
#             model="llama-3.1-8b-instant",
#             messages=[{"role": "user", "content": prompt}],
#             temperature=0,
#             stream=True,
#         )

#         for chunk in stream:
#             delta = chunk.choices[0].delta
#             if delta and delta.content:
#                 yield delta.content

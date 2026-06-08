from pathlib import Path

from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma

from app.core.config import settings

# -----------------------------
# PATHS
# -----------------------------
BASE_DIR = Path(__file__).resolve().parent.parent.parent

PDF_PATH = Path(__file__).with_name("web_design_criteria.pdf")
VECTOR_DB_PATH = BASE_DIR / "vector_db"

print("PDF Path:", PDF_PATH)
print("File Exists:", PDF_PATH.exists())

# -----------------------------
# LOAD PDF
# -----------------------------
loader = PyMuPDFLoader(str(PDF_PATH))
docs = loader.load()

print(f"\nPages Loaded: {len(docs)}")

# -----------------------------
# CHUNKING
# -----------------------------
splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200,
)

chunks = splitter.split_documents(docs)

print(f"Chunks Created: {len(chunks)}")

# Add metadata
for i, chunk in enumerate(chunks):
    chunk.metadata["chunk_id"] = i
    chunk.metadata["source"] = PDF_PATH.name

# -----------------------------
# EMBEDDINGS
# -----------------------------
embeddings = OpenAIEmbeddings(
    api_key=settings.OPEN_AI_KEY.get_secret_value(),
    model="text-embedding-3-small",
)

# -----------------------------
# CREATE VECTOR DATABASE
# -----------------------------
db = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    persist_directory=str(VECTOR_DB_PATH),
)

print("\n✅ Vector Database Created Successfully")
print("Saved At:", VECTOR_DB_PATH)

# -----------------------------
# TEST RETRIEVAL
# -----------------------------
retriever = db.as_retriever(
    search_type="similarity",
    search_kwargs={"k": 3},
)

query = "What payment gateways are recommended?"

results = retriever.invoke(query)

print(f"\nQuery: {query}")

for i, doc in enumerate(results, start=1):
    print("\n" + "=" * 80)
    print(f"RESULT {i}")
    print("=" * 80)
    print(doc.page_content[:1000])
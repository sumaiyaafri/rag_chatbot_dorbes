from pathlib import Path
import json

from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings, ChatOpenAI

from app.core.config import settings

# -----------------------------
# PATHS
# -----------------------------
BASE_DIR = Path(__file__).resolve().parent.parent.parent
VECTOR_DB_PATH = BASE_DIR / "vector_db"

# -----------------------------
# OPENAI EMBEDDINGS
# -----------------------------
embeddings = OpenAIEmbeddings(
    api_key=settings.OPEN_AI_KEY.get_secret_value(),
    model="text-embedding-3-small",
)

# -----------------------------
# LOAD VECTOR DB
# -----------------------------
db = Chroma(
    persist_directory=str(VECTOR_DB_PATH),
    embedding_function=embeddings,
)

retriever = db.as_retriever(
    search_kwargs={"k": 10}
)

# -----------------------------
# OPENAI LLM
# -----------------------------
llm = ChatOpenAI(
    api_key=settings.OPEN_AI_KEY.get_secret_value(),
    model="gpt-4.1-mini",
    temperature=0
)

# -----------------------------
# USER QUERY
# -----------------------------
query = input("\n🔍 Ask your question: ")

# -----------------------------
# RETRIEVE DOCUMENTS
# -----------------------------
docs = retriever.invoke(query)

# -----------------------------
# FORMAT DOCS FOR RERANKING
# -----------------------------
doc_text = "\n".join(
    f"DOCUMENT {i}\n{doc.page_content[:1200]}\n"
    for i, doc in enumerate(docs)
)

# -----------------------------
# GPT RERANKING
# -----------------------------
prompt = f"""
You are an expert retrieval system.

Task:
Rank the documents based on how well they answer the user question.

User Question:
{query}

Documents:
{doc_text}

Return ONLY a JSON array of document indexes sorted by relevance.

Example:
[2,0,5,1,3]
"""

response = llm.invoke(prompt)

# -----------------------------
# SAFE JSON PARSE
# -----------------------------
content = response.content.strip()

# remove markdown if any
if "```" in content:
    content = content.replace("```json", "").replace("```", "").strip()

try:
    ranking = json.loads(content)
except:
    print("\n⚠️ Rerank failed, using original order")
    ranking = list(range(len(docs)))

# -----------------------------
# REORDER DOCS
# -----------------------------
reranked_docs = [
    docs[i] for i in ranking if i < len(docs)
]

top_docs = reranked_docs[:3]

# -----------------------------
# PRINT RESULTS
# -----------------------------
print("\n" + "=" * 80)
print("🎯 TOP RERANKED RESULTS")
print("=" * 80)

for i, doc in enumerate(top_docs, start=1):
    print(f"\n🔹 RESULT {i}")
    print("-" * 60)
    print(doc.page_content[:800])

# -----------------------------
# BUILD FINAL CONTEXT
# -----------------------------
context = "\n\n".join(doc.page_content for doc in top_docs)

# -----------------------------
# FINAL GPT ANSWER
# -----------------------------
final_prompt = f"""
You are a helpful AI assistant.

Answer the question using ONLY the given context.
If the answer is not in the context, say "I don't know based on the provided document."

Context:
{context}

Question:
{query}
"""

answer = llm.invoke(final_prompt)

print("\n" + "=" * 80)
print("🧠 FINAL ANSWER")
print("=" * 80)
print(answer.content)
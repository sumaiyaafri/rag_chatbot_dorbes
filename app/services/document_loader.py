from langchain_community.document_loaders import PyMuPDFLoader

loader = PyMuPDFLoader("web_design_criteria.pdf")
docs = loader.load()

print((docs))
print(docs[0].page_content[:500])
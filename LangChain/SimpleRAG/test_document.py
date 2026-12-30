from app.ingestion.json_loader import JSONLoader
from app.ingestion.document_converter import DocumentConverter
from langchain_text_splitters import RecursiveCharacterTextSplitter


records = JSONLoader().load("data/questions.json")

converter = DocumentConverter()

documents = []

for record in records:
    document = converter.convert(record)
    documents.append(document)

print(f"Total documents created: {len(documents)}")

for document in documents:
    print("\nPage Content:")
    print(document.page_content)

    print("Metadata:")
    print(document.metadata)



splitter = RecursiveCharacterTextSplitter(
    chunk_size=100,
    chunk_overlap=20
)

chunks = splitter.split_documents(documents)


print(f"Total chunks created: {len(chunks)}")

for index, chunk in enumerate(chunks):
    print(f"\nChunk {index + 1}")
    print("Content:")
    print(chunk.page_content)
    print("Metadata:")
    print(chunk.metadata)
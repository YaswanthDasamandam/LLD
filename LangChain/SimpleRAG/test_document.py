from app.ingestion.json_loader import JSONLoader
from app.ingestion.document_converter import DocumentConverter

records = JSONLoader().load("data/questions.json")

converter = DocumentConverter()

document = converter.convert(records[0])

print("Page Content:")
print(document.page_content)

print("\nMetadata:")
print(document.metadata)
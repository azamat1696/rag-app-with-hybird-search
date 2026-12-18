from docling.document_converter import DocumentConverter
from docling.chunking import HybridChunker

converter = DocumentConverter()
chunker = HybridChunker()

def chunk_pdf(file_path: str):
    result = converter.convert(file_path)
    chunks = []
    for chunk in chunker.chunk(result.document):
        chunks.append(chunk.text)
    return chunks
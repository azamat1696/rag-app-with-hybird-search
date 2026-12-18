from fastapi import APIRouter
from db.qdrant import list_documents, delete_document
router = APIRouter(prefix="/documents",tags=["documents"])

 
@router.post("/")
async def get_documents():
    return list_documents()

@router.delete("/{document_id}")
async def remove_document(document_id: str):
    return delete_document(document_id)
from pathlib import Path
from fastapi import APIRouter,UploadFile,File,HTTPException
import uuid
from ingestion.pipline import ingest_pdf

router = APIRouter(prefix="/upload",tags=["upload"])

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

@router.post("/")
async def upload_file(file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="File must be a PDF")
    
    document_id = str(uuid.uuid4())

    filename = f'{uuid.uuid4()}.pdf'
    file_path = UPLOAD_DIR / filename

    with open(file_path, "wb") as f:
        f.write(await file.read())
    print(f"File uploaded successfully: {filename}")    
    result = ingest_pdf(file_path, document_id, filename)
    return {
        "message": "File uploaded successfully",
        "filename": filename,
        "path": str(file_path),
        "result": result,
        "document_id": document_id
        }
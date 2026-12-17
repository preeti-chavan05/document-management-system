from pathlib import Path
from fastapi import APIRouter, Depends, File, UploadFile, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Document, User
from app.schemas.document import DocumentOut
from app.dependencies.auth import get_current_user
from app.dependencies.permissions import can_upload_documents, can_view_all_documents, can_approve_documents
from app.services.file_service import save_upload, get_upload_path
from app.services.notification_service import create_notification

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post("/upload", response_model=DocumentOut, status_code=201)
async def upload_document(
    file: UploadFile = File(...),
    current_user: User = Depends(can_upload_documents),
    db: Session = Depends(get_db),
):
    stored_name, size = await save_upload(file)
    document = Document(
        original_filename=Path(file.filename or "file").name,
        stored_filename=stored_name,
        content_type=file.content_type,
        file_size=size,
        uploaded_by=current_user.id,
    )
    db.add(document)
    db.commit()
    db.refresh(document)

    # Notify users who have document approval permission.
    approvers = (
        db.query(User)
        .join(User.role)
        .join(User.role.property.mapper.class_.permissions)
        .filter_by(name="document:approve")
        .all()
    )
    for approver in approvers:
        create_notification(db, approver.id, f"New document uploaded: {document.original_filename}")
    return document


@router.get("/", response_model=list[DocumentOut])
def list_documents(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if any(p.name == "document:view_all" for p in current_user.role.permissions):
        return db.query(Document).order_by(Document.created_at.desc()).all()
    return db.query(Document).filter(Document.uploaded_by == current_user.id).order_by(Document.created_at.desc()).all()


@router.get("/{document_id}/download")
def download_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    document = db.query(Document).filter(Document.id == document_id).first()
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    can_view_all = any(p.name == "document:view_all" for p in current_user.role.permissions)
    if document.uploaded_by != current_user.id and not can_view_all:
        raise HTTPException(status_code=403, detail="You cannot access this document")
    path = get_upload_path(document.stored_filename)
    return FileResponse(path, filename=document.original_filename, media_type=document.content_type or "application/octet-stream")


@router.patch("/{document_id}/approve", response_model=DocumentOut)
def approve_document(
    document_id: int,
    current_user: User = Depends(can_approve_documents),
    db: Session = Depends(get_db),
):
    document = db.query(Document).filter(Document.id == document_id).first()
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    document.status = "approved"
    db.commit()
    db.refresh(document)
    create_notification(db, document.uploaded_by, f"Your document '{document.original_filename}' was approved.")
    return document


@router.delete("/{document_id}")
def delete_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    document = db.query(Document).filter(Document.id == document_id).first()
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    can_view_all = any(p.name == "document:view_all" for p in current_user.role.permissions)
    if document.uploaded_by != current_user.id and not can_view_all:
        raise HTTPException(status_code=403, detail="You cannot delete this document")
    get_upload_path(document.stored_filename).unlink(missing_ok=True)
    db.delete(document)
    db.commit()
    return {"message": "Document deleted"}

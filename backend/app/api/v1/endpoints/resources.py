from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.db.session import get_db
from app.models.resource import Resource
from app.models.user import User as UserModel
from app.schemas.resource import Resource as ResourceSchema
from app.api.deps import get_current_user
from app.tasks.celery_app import celery_app
from app.services.vector_store import vector_store
from sqlalchemy import select
import os

router = APIRouter()

@router.get("/", response_model=List[ResourceSchema])
async def list_resources(
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    """List all resources belonging to the current user."""
    result = await db.execute(select(Resource).filter(Resource.owner_id == current_user.id))
    resources = result.scalars().all()
    return resources

@router.post("/upload")
async def upload_resource(
    title: str,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    """Upload a new PDF resource and start processing."""
    upload_dir = "uploads"
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)
    
    file_path = os.path.join(upload_dir, f"{current_user.id}_{file.filename}")
    with open(file_path, "wb") as f:
        f.write(await file.read())
    
    new_resource = Resource(
        title=title,
        resource_type="pdf",
        file_path=file_path,
        owner_id=current_user.id,
        status="PENDING"
    )
    db.add(new_resource)
    await db.commit()
    await db.refresh(new_resource)
    
    celery_app.send_task("app.tasks.ingestion.process_resource", args=[new_resource.id])
    
    return {"message": "Upload successful, processing started", "resource_id": new_resource.id}

@router.delete("/{resource_id}")
async def delete_resource(
    resource_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    """Delete a resource and its associated vectors in Qdrant."""
    result = await db.execute(select(Resource).filter(Resource.id == resource_id, Resource.owner_id == current_user.id))
    resource = result.scalar_one_or_none()
    
    if not resource:
        raise HTTPException(status_code=404, detail="Resource not found")
    
    # 1. Delete from Qdrant
    await vector_store.delete_vectors(resource_id=resource.id)
    
    # 2. Delete local file
    if resource.file_path and os.path.exists(resource.file_path):
        os.remove(resource.file_path)
    
    # 3. Delete from DB
    await db.delete(resource)
    await db.commit()
    
    return {"message": "Resource deleted successfully"}

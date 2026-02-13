"""
Projects API - MongoDB Version
Handles project creation, retrieval, and file uploads
"""
from fastapi import APIRouter, Depends, HTTPException, File, UploadFile
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List
import os
import shutil
from datetime import datetime
from bson import ObjectId

from .. import schemas
from ..db.mongodb import get_database, get_sync_database
from ..db import crud_mongo
from ..db.models_mongo import ProjectCreate as MongoProjectCreate, DrawingCreate, DrawingRevisionCreate, DrawingType
from ..services.extraction_parser import PDFParser
from ..services.excel_manager import ExcelManager

import logging
logger = logging.getLogger("uvicorn")

router = APIRouter()

PROJECTS_DIR = "d:/steel/storage"  # Configure this in settings ideally


def _normalize_project(project: dict) -> dict:
    """Normalize project fields to handle both admin-created (project_name) and API-created (title) projects."""
    if "title" not in project and "project_name" in project:
        project["title"] = project["project_name"]
    if "client_name" not in project:
        project["client_name"] = project.get("created_by_admin", "N/A")
    if "folder_path" not in project:
        project_slug = (project.get("title", "") or "").replace(" ", "_").lower()
        project["folder_path"] = os.path.join(PROJECTS_DIR, project_slug)
    if "created_at" not in project:
        project["created_at"] = datetime.utcnow()
    
    # Ensure the folder exists on disk
    folder_path = project.get("folder_path", "")
    if folder_path:
        os.makedirs(folder_path, exist_ok=True)
    
    return project


@router.post("/", response_model=schemas.Project)
async def create_project(
    project: schemas.ProjectCreate, 
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Create a new project"""
    try:
        logger.info(f"Creating project: {project.title}")
        
        # Create folder on disk
        project_slug = project.title.replace(" ", "_").lower()
        folder_path = os.path.join(PROJECTS_DIR, project_slug)
        
        if not os.path.exists(folder_path):
            os.makedirs(folder_path)
            os.makedirs(os.path.join(folder_path, "drawings"))
        
        # Create project in MongoDB
        new_project = await crud_mongo.create_project(db, project, folder_path)
        logger.info(f"Project created in MongoDB with ID: {new_project['_id']}")
        
        # Convert to response schema
        return schemas.Project(
            id=str(new_project["_id"]),
            title=new_project["title"],
            client_name=new_project["client_name"],
            folder_path=new_project["folder_path"],
            created_at=new_project["created_at"],
            drawings=[]
        )
        
    except Exception as e:
        logger.error(f"Error creating project: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Server Error: {str(e)}")


@router.get("/", response_model=List[schemas.Project])
async def read_projects(
    skip: int = 0, 
    limit: int = 100, 
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get all projects"""
    try:
        projects = await crud_mongo.get_projects(db, skip=skip, limit=limit)
        
        result = []
        for project in projects:
            # Get drawings for this project
            drawings = await crud_mongo.get_project_drawings(db, str(project["_id"]))
            
            result.append(schemas.Project(
                id=str(project["_id"]),
                title=_normalize_project(project)["title"],
                client_name=_normalize_project(project)["client_name"],
                folder_path=_normalize_project(project)["folder_path"],
                created_at=_normalize_project(project)["created_at"],
                drawings=[
                    schemas.Drawing(
                        id=str(d["_id"]),
                        project_id=str(d["project_id"]),
                        filename=d["filename"],
                        drawing_no=d.get("drawing_no", ""),
                        revision_no=d.get("revision_no", ""),
                        description=d.get("description"),
                        drawing_type=d.get("drawing_type", "UNKNOWN"),
                        subfolder=d.get("subfolder", "Drawings"),
                        status=d.get("status", "Active"),
                        drawing_date=d.get("drawing_date"),
                        created_at=d.get("created_at", datetime.utcnow())
                    ) for d in drawings
                ]
            ))
        
        return result
        
    except Exception as e:
        logger.error(f"Error fetching projects: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{project_id}", response_model=schemas.Project)
async def read_project(
    project_id: str, 
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get a single project by ID"""
    try:
        project = await crud_mongo.get_project(db, project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        # Get drawings for this project
        drawings = await crud_mongo.get_project_drawings(db, project_id)
        
        _normalize_project(project)
        
        return schemas.Project(
            id=str(project["_id"]),
            title=project["title"],
            client_name=project["client_name"],
            folder_path=project["folder_path"],
            created_at=project["created_at"],
            drawings=[
                schemas.Drawing(
                    id=str(d["_id"]),
                    project_id=str(d["project_id"]),
                    filename=d["filename"],
                    drawing_no=d.get("drawing_no", ""),
                    revision_no=d.get("revision_no", ""),
                    description=d.get("description"),
                    drawing_type=d.get("drawing_type", "UNKNOWN"),
                    subfolder=d.get("subfolder", "Drawings"),
                    status=d.get("status", "Active"),
                    drawing_date=d.get("drawing_date"),
                    created_at=d.get("created_at", datetime.utcnow())
                ) for d in drawings
            ]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching project: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{project_id}")
async def delete_project(
    project_id: str, 
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Delete a project"""
    try:
        project = await crud_mongo.get_project(db, project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        _normalize_project(project)

        # Delete project folder
        if project.get("folder_path") and os.path.exists(project["folder_path"]):
            shutil.rmtree(project["folder_path"])
        
        # Delete from MongoDB
        success = await crud_mongo.delete_project(db, project_id)
        if not success:
            raise HTTPException(status_code=500, detail="Failed to delete project")
        
        return {"message": "Project deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting project: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{project_id}/upload")
async def upload_files(
    project_id: str,
    files: List[UploadFile] = File(...),
    is_last_batch: bool = True,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Upload PDF files to a project
    Note: This endpoint uses sync operations for file processing
    """
    # Get project
    project = await crud_mongo.get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    _normalize_project(project)
    project_slug = project["title"].replace(" ", "_").lower()
    drawings_dir = os.path.join(project["folder_path"], "drawings")
    
    try:
        if not os.path.exists(drawings_dir):
            os.makedirs(drawings_dir)
        
        logger.info(f"Received {len(files)} files for project {project_id}")
        
        extracted_data = []
        replaced_files = []  # Rich replacement info objects
        
        # Use sync database for file processing
        sync_db = get_sync_database()
        
        for file in files:
            try:
                # Determine subfolder from file path
                file_path_parts = file.filename.split("/")
                if len(file_path_parts) > 1:
                    subfolder = file_path_parts[-2]
                else:
                    subfolder = "Drawings"
                
                filename_only = os.path.basename(file.filename)
                
                logger.info(f"Processing {filename_only} for project {project_id}")

                # Check if file already exists
                existing_drawing = crud_mongo.get_drawing_by_filename_sync(
                    sync_db, project_id, filename_only
                )
                
                if existing_drawing:
                    # Collect rich replacement info for notification
                    replaced_files.append({
                        "filename": filename_only,
                        "drawing_no": existing_drawing.get("drawing_no", filename_only),
                        "revision": existing_drawing.get("revision_no", ""),
                        "date": existing_drawing.get("drawing_date", ""),
                        "description": existing_drawing.get("description", ""),
                        "remarks": existing_drawing.get("status", "Active")
                    })
                    logger.info(f"File {filename_only} already exists (ID: {existing_drawing.get('_id')}), will be updated")
                else:
                    logger.info(f"File {filename_only} is new")
                
                # Save file to disk
                subfolder_path = os.path.join(project["folder_path"], subfolder)
                if not os.path.exists(subfolder_path):
                    os.makedirs(subfolder_path)
                
                file_location = os.path.join(subfolder_path, filename_only)
                
                with open(file_location, "wb") as buffer:
                    shutil.copyfileobj(file.file, buffer)
                
                logger.info(f"Saved file to disk: {file_location}")
                
                # Extract PDF metadata
                try:
                    parser = PDFParser(file_location)
                    metadata = parser.extract_metadata()
                    logger.info(f"Metadata extracted for {filename_only}")
                except Exception as meta_err:
                    logger.error(f"Metadata extraction failed for {filename_only}: {meta_err}")
                    metadata = {}
                
                # Create or update drawing
                # Ensure project_id is string
                project_id_str = str(project_id)
                
                drawing_data = DrawingCreate(
                    project_id=project_id_str,
                    filename=filename_only,
                    drawing_no=metadata.get("drawing_no", ""),
                    revision_no=metadata.get("revision_no", ""),
                    description=metadata.get("description", ""),
                    drawing_type=metadata.get("drawing_type", DrawingType.UNKNOWN),
                    subfolder=subfolder,
                    status="Active",
                    drawing_date=metadata.get("drawing_date"),
                )
                
                if existing_drawing:
                    # Update existing drawing
                    crud_mongo.update_drawing_sync(
                        sync_db, 
                        str(existing_drawing["_id"]), 
                        drawing_data.dict(exclude={"project_id"})
                    )
                    drawing_id = str(existing_drawing["_id"])
                    logger.info(f"Updated drawing ID: {drawing_id}")
                else:
                    # Create new drawing
                    new_drawing = crud_mongo.create_drawing_sync(sync_db, drawing_data)
                    drawing_id = str(new_drawing["_id"])
                    logger.info(f"Created new drawing ID: {drawing_id}")
                
                # Create revision record
                revision_data = DrawingRevisionCreate(
                    revision_no=metadata.get("revision_no", ""),
                    drawing_date=metadata.get("drawing_date"),
                    status="Active",
                    filename=filename_only
                )
                
                # Ensure we pass strings for IDs
                crud_mongo.create_revision_sync(sync_db, drawing_id, revision_data, project_id_str)
                logger.info(f"Created revision for drawing {drawing_id}")
                
                extracted_data.append({
                    "filename": filename_only,
                    "drawing_no": metadata.get("drawing_no", ""),
                    "revision_no": metadata.get("revision_no", ""),
                    "description": metadata.get("description", ""),
                    "subfolder": subfolder
                })
                
            except Exception as e:
                logger.error(f"Error processing file {file.filename}: {e}")
                import traceback
                traceback.print_exc()
                continue
        
        return {
            "message": f"Uploaded {len(files)} files successfully",
            "extracted_data": extracted_data,
            "replaced_drawings": replaced_files
        }
        
    except Exception as e:
        logger.error(f"Error uploading files: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{project_id}/download/{report_type}")
async def download_report(
    project_id: str,
    report_type: str,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Download Excel reports"""
    from fastapi.responses import FileResponse
    
    project = await crud_mongo.get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    _normalize_project(project)

    # Map report type to actual filename
    filename_map = {
        "transmittal": "transmittal.xlsx",
        "log": "drawing_log.xlsx"
    }
    
    if report_type not in filename_map:
        raise HTTPException(status_code=400, detail=f"Invalid report type: {report_type}")
    
    report_filename = filename_map[report_type]
    report_path = os.path.join(project["folder_path"], report_filename)
    
    if not os.path.exists(report_path):
        logger.error(f"Report file not found: {report_path}")
        raise HTTPException(status_code=404, detail=f"Report {report_type} not found. Please upload files first.")
    
    return FileResponse(
        path=report_path,
        filename=report_filename,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )


@router.post("/{project_id}/generate_reports")
async def generate_reports(
    project_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Manually trigger generation of transmittal and drawing log reports.
    Called by frontend after file upload is complete.
    """
    try:
        project = await crud_mongo.get_project(db, project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        # Use sync database for report generation
        sync_db = get_sync_database()
        
        # Get all drawings for this project
        # Note: drawings store project_id as string (not ObjectId)
        all_drawings = list(sync_db.drawings.find({"project_id": project_id}))
        
        # Fallback: try with ObjectId if string query found nothing
        if not all_drawings:
            all_drawings = list(sync_db.drawings.find({"project_id": ObjectId(project_id)}))
        
        if not all_drawings:
            logger.warning(f"No drawings found for project {project_id}")
            return {"message": "No drawings found to generate reports"}
        
        # Prepare transmittal data
        transmittal_data = []
        for d in all_drawings:
            transmittal_data.append({
                "drawing_no": d.get("drawing_no", ""),
                "revision_no": d.get("revision_no", ""),
                "description": d.get("description", ""),
                "date": d.get("drawing_date", ""),
                "date_sent": d.get("created_at", datetime.utcnow()).strftime("%d/%m/%Y") if d.get("created_at") else "",
                "status": d.get("status", "Active"),
                "quantity": 1,
                "drawing_type": d.get("drawing_type", "UNKNOWN"),
                "remarks": d.get("status", "Active")
            })
        
        # Prepare drawing log data
        drawing_log_data = []
        for d in all_drawings:
            # Get revisions for this drawing
            # Note: drawing_id is stored as string in revisions
            drawing_id_str = str(d["_id"])
            revisions = list(sync_db.drawing_revisions.find({"drawing_id": drawing_id_str}))
            
            # Fallback: try with ObjectId if string query found nothing
            if not revisions:
                revisions = list(sync_db.drawing_revisions.find({"drawing_id": d["_id"]}))
            
            revs = []
            if revisions:
                for r in sorted(revisions, key=lambda x: x.get("created_at", datetime.utcnow())):
                    revs.append({
                        "rev": r.get("revision_no", ""),
                        "date": r.get("drawing_date", ""),
                        "status": r.get("status", "Active")
                    })
            else:
                revs.append({
                    "rev": d.get("revision_no", ""),
                    "date": d.get("drawing_date", ""),
                    "status": d.get("status", "Active")
                })
            
            drawing_log_data.append({
                "drawing_no": d.get("drawing_no", ""),
                "description": d.get("description", ""),
                "status": d.get("status", "Active"),
                "remarks": d.get("status", "Active"),
                "revision_no": d.get("revision_no", ""),
                "date": d.get("drawing_date", ""),
                "drawing_type": d.get("drawing_type", "UNKNOWN"),
                "revisions": revs
            })
        
        # Generate Excel files
        excel_manager = ExcelManager()
        
        _normalize_project(project)

        transmittal_path = os.path.join(project["folder_path"], "transmittal.xlsx")
        excel_manager.create_transmittal(transmittal_data, transmittal_path, project["title"])
        logger.info(f"Generated transmittal report: {transmittal_path}")
        
        log_path = os.path.join(project["folder_path"], "drawing_log.xlsx")
        excel_manager.update_drawing_log(drawing_log_data, log_path)
        logger.info(f"Generated drawing log report: {log_path}")
        
        return {
            "message": "Reports generated successfully",
            "transmittal": "transmittal.xlsx",
            "drawing_log": "drawing_log.xlsx"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating reports: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Report generation failed: {str(e)}")

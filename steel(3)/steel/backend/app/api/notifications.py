from fastapi import APIRouter, HTTPException, BackgroundTasks, Depends
from pydantic import BaseModel
from typing import List, Optional
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from ..core.config import settings
from ..db.mongodb import get_database
import logging

router = APIRouter()
logger = logging.getLogger("uvicorn")

class NotificationRequest(BaseModel):
    drawing_name: str
    revision: str
    recipient_emails: List[str]
    date: Optional[str] = None
    remarks: Optional[str] = None

class ReplacedDrawingInfo(BaseModel):
    filename: str
    drawing_no: Optional[str] = ""
    revision: Optional[str] = ""
    date: Optional[str] = ""
    description: Optional[str] = ""
    remarks: Optional[str] = ""

class ReplacementNotificationRequest(BaseModel):
    project_id: str
    project_name: str
    replaced_by_username: str
    replaced_drawings: List[ReplacedDrawingInfo]

def send_email_task(request: NotificationRequest):
    try:
        msg = MIMEMultipart()
        msg['From'] = settings.SMTP_FROM_EMAIL
        msg['To'] = ", ".join(request.recipient_emails)
        msg['Subject'] = f"Drawing Update: {request.drawing_name} (Rev {request.revision})"

        body = f"""
        <html>
          <body>
            <h2>Drawing Updated</h2>
            <p>The following drawing has been replaced/updated:</p>
            <ul>
              <li><strong>Drawing Name:</strong> {request.drawing_name}</li>
              <li><strong>Revision:</strong> {request.revision}</li>
              <li><strong>Date:</strong> {request.date or 'N/A'}</li>
              <li><strong>Remarks:</strong> {request.remarks or 'N/A'}</li>
            </ul>
            <p>Please check the portal for the latest version.</p>
          </body>
        </html>
        """
        msg.attach(MIMEText(body, 'html'))

        with smtplib.SMTP(settings.SMTP_SERVER, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
            server.send_message(msg)
            
        logger.info(f"Email sent successfully to {request.recipient_emails}")

    except Exception as e:
        logger.error(f"Failed to send email: {e}")


def send_replacement_email_task(admin_emails: List[str], project_name: str, replaced_by: str, drawings: List[dict]):
    """Send a single consolidated email about all replaced drawings to admin(s)."""
    try:
        msg = MIMEMultipart()
        msg['From'] = settings.SMTP_FROM_EMAIL
        msg['To'] = ", ".join(admin_emails)
        msg['Subject'] = f"⚠️ Drawing Replacement Alert - Project: {project_name}"

        # Build the drawings table rows
        drawing_rows = ""
        for d in drawings:
            drawing_rows += f"""
            <tr>
              <td style="padding: 8px; border: 1px solid #ddd;">{d.get('filename', 'N/A')}</td>
              <td style="padding: 8px; border: 1px solid #ddd;">{d.get('drawing_no', 'N/A')}</td>
              <td style="padding: 8px; border: 1px solid #ddd;">{d.get('revision', 'N/A')}</td>
              <td style="padding: 8px; border: 1px solid #ddd;">{d.get('description', 'N/A')}</td>
            </tr>"""

        body = f"""
        <html>
          <body style="font-family: Arial, sans-serif; color: #333;">
            <div style="background: linear-gradient(135deg, #1e293b, #0f172a); padding: 20px; border-radius: 8px;">
              <h2 style="color: #f59e0b; margin: 0;">⚠️ Drawing Replacement Detected</h2>
            </div>
            
            <div style="padding: 20px;">
              <p style="font-size: 16px;">The following drawings have been <strong>replaced/updated</strong> in the system:</p>
              
              <table style="width: 100%; border-collapse: collapse; margin: 16px 0;">
                <tr style="background-color: #2563eb; color: white;">
                  <th style="padding: 10px; border: 1px solid #ddd; text-align: left;">Filename</th>
                  <th style="padding: 10px; border: 1px solid #ddd; text-align: left;">Drawing No.</th>
                  <th style="padding: 10px; border: 1px solid #ddd; text-align: left;">Revision</th>
                  <th style="padding: 10px; border: 1px solid #ddd; text-align: left;">Description</th>
                </tr>
                {drawing_rows}
              </table>
              
              <div style="background: #f8fafc; padding: 12px 16px; border-left: 4px solid #2563eb; border-radius: 4px; margin: 16px 0;">
                <p style="margin: 4px 0;"><strong>Project:</strong> {project_name}</p>
                <p style="margin: 4px 0;"><strong>Replaced by:</strong> {replaced_by}</p>
                <p style="margin: 4px 0;"><strong>Total files replaced:</strong> {len(drawings)}</p>
              </div>
              
              <p>Please log in to the <strong>SteelFlow Portal</strong> to review the updated drawings.</p>
            </div>
          </body>
        </html>
        """
        msg.attach(MIMEText(body, 'html'))

        with smtplib.SMTP(settings.SMTP_SERVER, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
            server.send_message(msg)
            
        logger.info(f"Replacement notification email sent to admins: {admin_emails}")

    except Exception as e:
        logger.error(f"Failed to send replacement notification email: {e}")


@router.post("/send-notification")
async def send_notification(request: NotificationRequest, background_tasks: BackgroundTasks):
    """
    Sends an email notification for a replaced drawing.
    """
    background_tasks.add_task(send_email_task, request)
    return {"message": "Notification queued"}


@router.post("/send-replacement-notification")
async def send_replacement_notification(
    request: ReplacementNotificationRequest,
    background_tasks: BackgroundTasks,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Sends replacement notification emails to the admin(s) of the project.
    Automatically fetches admin emails from the project's created_by_admin field,
    and also includes all other active admin emails.
    """
    try:
        # Get the project to find the creator admin
        project = await db.projects.find_one({"_id": ObjectId(request.project_id)})
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        admin_emails = set()
        
        # Get the creator admin's email
        created_by_admin_id = project.get("created_by_admin")
        if created_by_admin_id:
            try:
                admin = await db.admins.find_one({"_id": ObjectId(created_by_admin_id)})
                if admin and admin.get("email"):
                    admin_emails.add(admin["email"])
            except Exception:
                pass
        
        # Also get all active admin emails as fallback/CC
        async for admin in db.admins.find({"status": "active"}):
            if admin.get("email"):
                admin_emails.add(admin["email"])
        
        if not admin_emails:
            logger.warning(f"No admin emails found for project {request.project_id}")
            return {"message": "No admin emails found", "emails_sent_to": []}
        
        admin_email_list = list(admin_emails)
        
        # Convert drawings to dicts
        drawings_data = [d.dict() for d in request.replaced_drawings]
        
        # Send email in background
        background_tasks.add_task(
            send_replacement_email_task,
            admin_email_list,
            request.project_name,
            request.replaced_by_username,
            drawings_data
        )
        
        logger.info(f"Replacement notification queued for admins: {admin_email_list}")
        return {
            "message": "Replacement notification sent to admins",
            "emails_sent_to": admin_email_list
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error sending replacement notification: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/config/emails")
async def get_email_config(db: AsyncIOMotorDatabase = Depends(get_database)):
    """
    Returns admin emails for the notification recipients dropdown.
    Fetches from the admins collection in MongoDB.
    """
    try:
        emails = []
        async for admin in db.admins.find({"status": "active"}):
            if admin.get("email"):
                emails.append(admin["email"])
        return {"emails": emails}
    except Exception as e:
        logger.error(f"Error fetching admin emails: {e}")
        return {"emails": []}

"""
Email Service for SteelFlow
Handles sending email notifications to users
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
import logging

from ..core.config import settings

logger = logging.getLogger("uvicorn")


class EmailService:
    """Service for sending emails"""
    
    def __init__(self):
        self.smtp_server = settings.SMTP_SERVER
        self.smtp_port = settings.SMTP_PORT
        self.smtp_username = settings.SMTP_USERNAME
        self.smtp_password = settings.SMTP_PASSWORD
        self.from_email = settings.SMTP_FROM_EMAIL
    
    def send_email(
        self,
        to_email: str,
        subject: str,
        body_html: str,
        body_text: Optional[str] = None
    ) -> bool:
        """
        Send an email to a recipient
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            body_html: HTML body content
            body_text: Plain text body content (optional)
        
        Returns:
            bool: True if email sent successfully, False otherwise
        """
        try:
            # Create message
            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = self.from_email
            message["To"] = to_email
            
            # Add plain text version if provided
            if body_text:
                part1 = MIMEText(body_text, "plain")
                message.attach(part1)
            
            # Add HTML version
            part2 = MIMEText(body_html, "html")
            message.attach(part2)
            
            # Connect to SMTP server and send
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()  # Upgrade to secure connection
                server.login(self.smtp_username, self.smtp_password)
                server.sendmail(self.from_email, to_email, message.as_string())
            
            logger.info(f"Email sent successfully to {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {str(e)}")
            return False
    
    def send_project_assignment_email(
        self,
        user_email: str,
        user_name: str,
        project_name: str,
        admin_name: str,
        role: str
    ) -> bool:
        """
        Send project assignment notification to user
        
        Args:
            user_email: User's email address
            user_name: User's name
            project_name: Name of the assigned project
            admin_name: Name of the admin who assigned the project
            role: Role assigned (viewer, editor, admin)
        
        Returns:
            bool: True if email sent successfully, False otherwise
        """
        subject = f"Project Assigned: {project_name}"
        
        # HTML body
        body_html = f"""
        <html>
            <head>
                <style>
                    body {{
                        font-family: Arial, sans-serif;
                        line-height: 1.6;
                        color: #333;
                    }}
                    .container {{
                        max-width: 600px;
                        margin: 0 auto;
                        padding: 20px;
                        border: 1px solid #ddd;
                        border-radius: 8px;
                        background-color: #f9f9f9;
                    }}
                    .header {{
                        background-color: #3b82f6;
                        color: white;
                        padding: 20px;
                        border-radius: 8px 8px 0 0;
                        text-align: center;
                    }}
                    .content {{
                        background-color: white;
                        padding: 30px;
                        border-radius: 0 0 8px 8px;
                    }}
                    .highlight {{
                        background-color: #eff6ff;
                        padding: 15px;
                        border-left: 4px solid #3b82f6;
                        margin: 20px 0;
                    }}
                    .role-badge {{
                        background-color: #10b981;
                        color: white;
                        padding: 5px 15px;
                        border-radius: 20px;
                        font-weight: bold;
                        text-transform: uppercase;
                    }}
                    .footer {{
                        margin-top: 30px;
                        padding-top: 20px;
                        border-top: 1px solid #ddd;
                        font-size: 12px;
                        color: #666;
                        text-align: center;
                    }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>🎯 Project Assignment Notification</h1>
                    </div>
                    <div class="content">
                        <p>Dear <strong>{user_name}</strong>,</p>
                        
                        <p>You have been assigned to a new project in SteelFlow.</p>
                        
                        <div class="highlight">
                            <h2 style="margin-top: 0;">📁 Project Details</h2>
                            <p><strong>Project Name:</strong> {project_name}</p>
                            <p><strong>Your Role:</strong> <span class="role-badge">{role}</span></p>
                            <p><strong>Assigned By:</strong> {admin_name}</p>
                        </div>
                        
                        <h3>🔑 Access Permissions</h3>
                        <p>Based on your <strong>{role}</strong> role, you have the following permissions:</p>
                        <ul>
"""
        
        # Add role-specific permissions
        if role == "viewer":
            body_html += """
                            <li>✓ View project drawings and details</li>
                            <li>✗ Upload or edit files</li>
                            <li>✗ Delete content</li>
                        </ul>
"""
        elif role == "editor":
            body_html += """
                            <li>✓ View project drawings and details</li>
                            <li>✓ Upload and edit files</li>
                            <li>✗ Delete content</li>
                            <li>✗ Manage permissions</li>
                        </ul>
"""
        else:  # admin role
            body_html += """
                            <li>✓ View project drawings and details</li>
                            <li>✓ Upload and edit files</li>
                            <li>✓ Delete content</li>
                            <li>✓ Manage user permissions</li>
                        </ul>
"""
        
        body_html += f"""
                        <p style="margin-top: 30px;">
                            <strong>Next Steps:</strong><br>
                            1. Log in to SteelFlow using your credentials<br>
                            2. Navigate to your projects dashboard<br>
                            3. Select "<strong>{project_name}</strong>" to start working
                        </p>
                        
                        <p style="margin-top: 20px;">
                            If you have any questions or need assistance, please contact your administrator.
                        </p>
                        
                        <div class="footer">
                            <p>This is an automated notification from SteelFlow.<br>
                            Please do not reply to this email.</p>
                        </div>
                    </div>
                </div>
            </body>
        </html>
        """
        
        # Plain text version
        body_text = f"""
Project Assignment Notification

Dear {user_name},

You have been assigned to a new project in SteelFlow.

Project Details:
- Project Name: {project_name}
- Your Role: {role.upper()}
- Assigned By: {admin_name}

Your access permissions as a {role}:
"""
        
        if role == "viewer":
            body_text += "- View project drawings and details\n"
        elif role == "editor":
            body_text += "- View project drawings and details\n- Upload and edit files\n"
        else:
            body_text += "- View project drawings and details\n- Upload and edit files\n- Delete content\n- Manage user permissions\n"
        
        body_text += f"""
Next Steps:
1. Log in to SteelFlow using your credentials
2. Navigate to your projects dashboard
3. Select "{project_name}" to start working

If you have any questions, please contact your administrator.

---
This is an automated notification from SteelFlow.
Please do not reply to this email.
"""
        
        return self.send_email(user_email, subject, body_html, body_text)


# Create singleton instance
email_service = EmailService()

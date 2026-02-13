"""
Interactive Email Configuration Setup
This script helps you configure SMTP email settings
"""

def setup_email_config():
    print("=" * 60)
    print("📧 STEELFLOW EMAIL CONFIGURATION SETUP")
    print("=" * 60)
    print()
    
    print("To send emails, you need a Gmail App Password.")
    print()
    print("🔑 HOW TO GET GMAIL APP PASSWORD:")
    print("-" * 60)
    print("1. Go to: https://myaccount.google.com/apppasswords")
    print("2. Login with your Gmail account")
    print("3. Enable 2-Step Verification (if not enabled)")
    print("4. Create App Password:")
    print("   - Select app: 'Mail'")
    print("   - Select device: 'Windows Computer'")
    print("   - Click 'Generate'")
    print("5. Copy the 16-character password shown")
    print()
    print("-" * 60)
    print()
    
    print("Please enter your email details:")
    print()
    
    # Get email
    email = input("Your Gmail address (e.g., john@gmail.com): ").strip()
    
    # Get app password
    print()
    print("Paste your 16-character App Password from Google:")
    print("(It looks like: abcd efgh ijkl mnop)")
    app_password = input("App Password: ").strip().replace(" ", "")
    
    print()
    print("=" * 60)
    print("✅ PLEASE UPDATE YOUR .ENV FILE")
    print("=" * 60)
    print()
    print("Open this file in a text editor:")
    print("   d:\\steel 4\\steel(3)\\steel\\backend\\.env")
    print()
    print("Find these lines:")
    print("   SMTP_USERNAME=your_actual_gmail@gmail.com")
    print("   SMTP_PASSWORD=your_16_character_app_password_here")
    print("   SMTP_FROM_EMAIL=your_actual_gmail@gmail.com")
    print()
    print("Replace them with:")
    print(f"   SMTP_USERNAME={email}")
    print(f"   SMTP_PASSWORD={app_password}")
    print(f"   SMTP_FROM_EMAIL={email}")
    print()
    print("=" * 60)
    print()
    
    # Generate the full .env content
    env_content = f"""# MongoDB Configuration
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=steelflow_db

# JWT Security Settings
SECRET_KEY=steelflow-secret-key-change-this-in-production-2024
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Email Configuration (SMTP)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME={email}
SMTP_PASSWORD={app_password}
SMTP_FROM_EMAIL={email}
"""
    
    # Optionally save to file
    print("Would you like me to update the .env file automatically? (y/n): ", end="")
    update = input().strip().lower()
    
    if update == 'y':
        try:
            with open('.env', 'w') as f:
                f.write(env_content)
            print()
            print("✅ .env file updated successfully!")
            print()
            print("🔄 NEXT STEP: Restart your backend server")
            print("   cd d:\\steel 4\\steel(3)\\steel\\backend")
            print("   .\\run_server.bat")
            print()
        except Exception as e:
            print(f"❌ Error updating file: {e}")
            print("Please update it manually using the values shown above.")
    else:
        print()
        print("Please update the .env file manually with the values shown above.")
    
    print()
    print("=" * 60)
    print("🎯 AFTER UPDATING .ENV FILE:")
    print("=" * 60)
    print("1. Restart the backend server")
    print("2. Go to Admin Dashboard")
    print("3. Click 'Send Email' on any user")
    print("4. Email should send successfully!")
    print("=" * 60)


if __name__ == "__main__":
    setup_email_config()

import os
import schedule
import time
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload, MediaFileUpload
import io

# --- Configuration ---
# IMPORTANT: You must have a 'credentials.json' file from Google Cloud Console.
CREDENTIALS_FILE = 'credentials.json' 
# This scope allows the script to create files in your Google Drive.
SCOPES = ['https://www.googleapis.com/auth/drive.file']
# The local directory containing the data files to back up.
LOCAL_DATA_DIR = 'data'
# The name of the folder in Google Drive where backups will be stored.
GDRIVE_BACKUP_FOLDER = 'DSA_WEB_APP_Backups'

def get_gdrive_service():
    """Authenticates with the Google Drive API and returns a service object."""
    creds = None
    # The file token.json stores the user's access and refresh tokens.
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            # If credentials have expired, refresh them.
            creds.refresh(Request())
        else:
            # Otherwise, prompt the user to log in and authorize.
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        
        # Save the credentials for the next run.
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
            
    return build('drive', 'v3', credentials=creds)

def get_or_create_folder(service, folder_name):
    """Check if a folder exists in Google Drive and return its ID, or create it."""
    try:
        # Search for the folder.
        query = f"mimeType='application/vnd.google-apps.folder' and name='{folder_name}' and trashed=false"
        response = service.files().list(q=query, spaces='drive', fields='files(id, name)').execute()
        files = response.get('files', [])
        
        if files:
            # Folder exists, return its ID.
            print(f"Found backup folder '{folder_name}'.")
            return files[0].get('id')
        else:
            # Folder does not exist, create it.
            print(f"Backup folder '{folder_name}' not found. Creating it...")
            file_metadata = {
                'name': folder_name,
                'mimeType': 'application/vnd.google-apps.folder'
            }
            folder = service.files().create(body=file_metadata, fields='id').execute()
            print(f"Created backup folder '{folder_name}'.")
            return folder.get('id')
    except Exception as e:
        print(f"An error occurred while checking/creating the backup folder: {e}")
        return None

def upload_files_to_drive():
    """Finds and uploads local data files to a specific Google Drive folder."""
    service = get_gdrive_service()
    folder_id = get_or_create_folder(service, GDRIVE_BACKUP_FOLDER)
    
    if not folder_id:
        print("Could not find or create the Google Drive backup folder. Aborting.")
        return
        
    print("Starting daily backup of local data files to Google Drive...")
    
    try:
        # List files in the local data directory.
        for filename in os.listdir(LOCAL_DATA_DIR):
            local_path = os.path.join(LOCAL_DATA_DIR, filename)
            if os.path.isfile(local_path):
                # Create a timestamp for the backup file to avoid overwriting.
                timestamp = time.strftime("%Y%m%d-%H%M%S")
                backup_file_name = f"{timestamp}-{filename}"
                
                print(f"Uploading {filename} as {backup_file_name}...")
                
                # Metadata for the file to be uploaded.
                file_metadata = {
                    'name': backup_file_name,
                    'parents': [folder_id]
                }
                
                # Prepare the file for upload.
                media = MediaFileUpload(local_path)
                
                # Upload the file.
                service.files().create(
                    body=file_metadata,
                    media_body=media,
                    fields='id'
                ).execute()
        
        print("Backup to Google Drive completed successfully.")

    except Exception as e:
        print(f"An error occurred during the upload: {e}")

def run_upload_schedule():
    """Schedules the backup job to run daily."""
    # Schedule the job to run every day at a specific time (e.g., 2:00 AM).
    schedule.every().day.at("02:00").do(upload_files_to_drive)
    
    print("Google Drive upload job scheduled. The script will now run in the background.")
    
    # Initial run immediately after starting.
    upload_files_to_drive()
    
    while True:
        schedule.run_pending()
        time.sleep(60) # Check for pending jobs every minute

if __name__ == '__main__':
    run_upload_schedule()

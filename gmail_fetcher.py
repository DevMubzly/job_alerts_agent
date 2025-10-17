import os.path
import base64
import re
from bs4 import BeautifulSoup
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

SCOPES = ['https://www.googleapis.com/auth/gmail.readonly', 'https://www.googleapis.com/auth/gmail.modify']

def _parse_linkedin_email(soup):
    """Specific parser for LinkedIn email formats."""
    jobs = []
    processed_urls = set()
    # This regex is specifically for LinkedIn job links
    job_links = soup.find_all('a', href=re.compile(r"linkedin.com/jobs/view/"))

    for link in job_links:
        job_url = link['href']
        if '?' in job_url:
            job_url = job_url.split('?')[0]

        if job_url not in processed_urls:
            parent_element = link.parent
            description_text = "No description found."
            if parent_element:
                description_text = " ".join(parent_element.get_text(separator=' ', strip=True).split())

            if description_text:
                jobs.append({"url": job_url, "description": description_text})
                processed_urls.add(job_url)
    return jobs

def _parse_generic_email(soup):
    """A generic fallback parser for any email format."""
    jobs = []
    processed_urls = set()
    # This regex finds ANY plausible job link
    job_links = soup.find_all('a', href=re.compile(r"/jobs?/|/careers?/|/openings?/", re.IGNORECASE))
    description_text = " ".join(soup.get_text(separator=' ', strip=True).split())

    for link in job_links:
        job_url = link['href']
        if job_url not in processed_urls:
            jobs.append({"url": job_url, "description": description_text})
            processed_urls.add(job_url)
    return jobs

def fetch_emails():
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists('credentials.json'):
                print("Error: `credentials.json` not found.")
                return []
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    try:
        service = build('gmail', 'v1', credentials=creds)
        
        # A more generic search query
        query = 'is:unread subject:("job alert" OR "new jobs" OR "career opportunity" OR "new role")'
        result = service.users().messages().list(userId='me', q=query).execute()
        messages = result.get('messages', [])

        if not messages:
            print("No new job-related emails found.")
            return []
        
        print(f"Found {len(messages)} new email(s) to process.")
        
        jobs_list = []

        for msg in messages:
            msg_data = service.users().messages().get(userId='me', id=msg['id']).execute()
            payload = msg_data['payload']
            headers = payload['headers']
            
            sender = next((header['value'] for header in headers if header['name'] == 'From'), 'unknown')
            
            html_part = None
            if 'parts' in payload:
                for part in payload['parts']:
                    if part['mimeType'] == 'text/html':
                        html_part = part
                        break
            
            if not html_part:
                continue

            data = html_part['body']['data']
            byte_code = base64.urlsafe_b64decode(data)
            html_content = byte_code.decode("utf-8")
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # --- Smart Parser Selection ---
            if 'linkedin.com' in sender:
                print(f"Using LinkedIn parser for email from {sender}...")
                extracted_jobs = _parse_linkedin_email(soup)
            else:
                print(f"Using generic parser for email from {sender}...")
                extracted_jobs = _parse_generic_email(soup)
            
            if extracted_jobs:
                jobs_list.extend(extracted_jobs)
                print(f"Extracted {len(extracted_jobs)} job(s) from this email.")

            service.users().messages().modify(userId='me', id=msg['id'], body={'removeLabelIds': ['UNREAD']}).execute()

        print(f"Extracted a total of {len(jobs_list)} unique job listings.")
        return jobs_list

    except Exception as error:
        print(f'An error occurred during email processing: {error}')
        return []

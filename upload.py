
import csv
import os
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload


# SETTINGS
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

MAX_PER_RUN = 6

CSV_FILE = "videos.csv"
CLIENT_FILE = "client_secret.json"

VALID_ACCOUNTS = ["account1", "account2"]


# SAVE CSV
def save_csv(rows, fields):
    with open(CSV_FILE, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


# CONNECT YOUTUBE ACCOUNT
def get_service(channel):

    token = f"token_{channel}.json"
    creds = None

    if os.path.exists(token):
        creds = Credentials.from_authorized_user_file(
            token, SCOPES
        )

    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())

    if not creds or not creds.valid:

        flow = InstalledAppFlow.from_client_secrets_file(
            CLIENT_FILE, SCOPES
        )

        creds = flow.run_local_server(port=0)

    with open(token, "w", encoding="utf-8") as f:
        f.write(creds.to_json())

    return build(
        "youtube",
        "v3",
        credentials=creds
    )


# UPLOAD VIDEO
def upload(service, row):

    video_path = Path(row["file"])

    if not video_path.is_file():
        raise FileNotFoundError(
            f"Video not found: {video_path}"
        )

    body = {
        "snippet": {
            "title": row["title"],
            "description": row["description"],
            "tags": [
                tag.strip()
                for tag in row["tags"].split(";")
                if tag.strip()
            ],
            "categoryId": "20"
        },

        "status": {
            "privacyStatus": "private",
            "publishAt": row["publish_at"],
            "selfDeclaredMadeForKids": False
        }
    }

    media = MediaFileUpload(
        str(video_path),
        chunksize=8 * 1024 * 1024,
        resumable=True
    )

    request = service.videos().insert(
        part="snippet,status",
        body=body,
        media_body=media
    )

    response = None

    while response is None:

        status, response = request.next_chunk()

        if status:
            progress = int(status.progress() * 100)
            print(f"Upload progress: {progress}%")

    return response["id"]


# MAIN PROGRAM
def main():

    if not Path(CSV_FILE).is_file():
        print("ERROR: videos.csv not found!")
        return

    if not Path(CLIENT_FILE).is_file():
        print("ERROR: client_secret.json not found!")
        return

    # READ CSV
    with open(
        CSV_FILE,
        newline="",
        encoding="utf-8-sig"
    ) as f:

        reader = csv.DictReader(f)

        fields = reader.fieldnames
        rows = list(reader)

    required_fields = [
        "file",
        "title",
        "description",
        "tags",
        "publish_at",
        "channel",
        "status"
    ]

    if not fields or not all(
        field in fields for field in required_fields
    ):
        print("ERROR: CSV headers are incorrect!")
        print("Required:", required_fields)
        return

    # ADD VIDEO ID COLUMN
    if "video_id" not in fields:
        fields.append("video_id")

        for row in rows:
            row.setdefault("video_id", "")

        save_csv(rows, fields)

    services = {}

    count = 0

    # PROCESS VIDEOS
    for row in rows:

        if row["status"].strip().lower() != "pending":
            continue

        if count >= MAX_PER_RUN:
            break

        channel = row["channel"].strip()

        if channel not in VALID_ACCOUNTS:
            print("Invalid account:", channel)
            continue

        try:

            # CONNECT ACCOUNT
            if channel not in services:

                print(f"\nConnecting {channel}...")

                services[channel] = get_service(channel)

            print("\nUploading:", row["title"])

            # UPLOAD
            video_id = upload(
                services[channel],
                row
            )

            # UPDATE STATUS
            row["status"] = "done"
            row["video_id"] = video_id

            # SAVE IMMEDIATELY
            save_csv(rows, fields)

            count += 1

            print("Uploaded successfully!")
            print("Video ID:", video_id)

        except Exception as e:

            print("\nUpload failed:", row["title"])
            print("Error:", str(e))

            break

    print("\n--------------------------------")
    print("UPLOAD SESSION COMPLETED")
    print("Successful uploads:", count)
    print("--------------------------------")


if __name__ == "__main__":
    main()

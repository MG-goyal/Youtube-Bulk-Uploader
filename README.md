YouTube Bulk Uploader
A small Python tool that uploads many videos to YouTube in one go. You describe each video in a CSV file, and the tool uploads them to your channel through the YouTube Data API, either publishing them right away or scheduling them for a later time.
How it works
The project has two parts: a backend script that does the uploading, and a simple Streamlit front end to control it.
Backend: upload.py
upload.py is the pure Python backend. When it runs, it:
1.  Connects to your YouTube account using the YouTube Data API and your OAuth credentials.
2.  Reads videos.csv, which holds the details of every video: title, description, tags, and the date and time to publish.
3.  Finds the matching video file in the videos folder.
4.  Uploads each pending video to your channel.
5.  Schedules the video if its publish time is in the future, or publishes it straight away if the time has already passed.
6.  Marks each row as done, so rows that failed stay pending and are picked up on the next run.
Front end: app.py
app.py is a Streamlit app that acts as a front end for the backend. It does no uploading itself. It gives you four simple controls:
1.  View CSV: shows the contents of your videos CSV file.
2.  Upload progress: shows how many videos are done and how many are still pending.
3.  Save CSV: lets you edit rows in the table and save your changes back to the CSV file.
4.  Upload: runs upload.py for you with one click.
Project structure
youtube-bulk-uploader/
  upload.py        # backend: reads the CSV and uploads to YouTube
  app.py           # Streamlit front end
  videos.csv       # your video details (not stored in Git)
  videos/          # your video files (not stored in Git)
  client_secret.json   # Google API credentials (not stored in Git)
  token_*.json     # saved login tokens (not stored in Git)
  .gitignore
The CSV file
Each row describes one video. Typical columns are:
• title: the video title
• description: the video description
• tags: the tags you want, separated by commas
• publish time: when the video should go live
• status: pending or done, updated by the script
Check the column names in your own videos.csv and keep this list in sync with them.
Setup
1.  Install Python 3.
2.  Install the requirements: pip install google-api-python-client google-auth-oauthlib streamlit pandas
3.  In the Google Cloud Console, create a project, enable the YouTube Data API v3, and create OAuth credentials for a desktop app.
4.  Download the credentials file and save it as client_secret.json in the project folder.
5.  Put your videos in the videos folder and fill in videos.csv.
Running it
To use the front end:
streamlit run app.py
To run the uploader directly:
python upload.py
The first run opens a browser window so you can log in to your YouTube account. After that, the login is saved in a token file and reused.
Important notes
• Keep secrets private. Never commit client_secret.json or your token files. Anyone with them can access your channel. They are already listed in .gitignore.
• Daily upload limit. YouTube limits how many videos a channel can upload per day. If you hit it, the script stops safely. Wait about a day and run it again, and it carries on with the pending videos.
• Emojis in titles. On Windows, emojis in titles can crash the script's printing. Adding import sys and sys.stdout.reconfigure(encoding="utf-8") at the top of upload.py fixes this.
Tech used
Python, YouTube Data API v3, Streamlit, CSV.

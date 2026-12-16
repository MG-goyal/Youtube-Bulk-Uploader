import subprocess
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

CSV = Path("videos.csv")
COLUMNS = ["file", "title", "description", "tags", "channel", "publish_at", "status", "video_id"]

st.set_page_config(page_title="Shorts Uploader", layout="wide")
st.title("Shorts Uploader")

# 1. Add video files
st.header("1. Add video files")
files = st.file_uploader("Drop your videos here", type=["mp4", "mov"], accept_multiple_files=True)
if files and st.button("Save videos to folder"):
    for f in files:
        Path(f.name).write_bytes(f.getbuffer())
    st.success(f"Saved {len(files)} videos")

# 2. Edit the schedule table
st.header("2. Edit schedule")
if CSV.exists():
    df = pd.read_csv(CSV, dtype=str, encoding="utf-8-sig").fillna("")
else:
    df = pd.DataFrame(columns=COLUMNS)

edited = st.data_editor(df, num_rows="dynamic", use_container_width=True)

if "status" in edited.columns:
    pending = (edited["status"].str.strip().str.lower() == "pending").sum()
    done = (edited["status"].str.strip().str.lower() == "done").sum()
    c1, c2 = st.columns(2)
    c1.metric("Pending", int(pending))
    c2.metric("Done", int(done))

if st.button("Save CSV"):
    edited.to_csv(CSV, index=False, encoding="utf-8-sig")
    st.success("videos.csv saved")

# 3. Run the upload script
st.header("3. Upload")
st.write("Save the CSV first. A browser window opens the first time for each channel login.")
if st.button("Run upload now"):
    with st.spinner("Uploading, please wait..."):
        result = subprocess.run(
            [sys.executable, "upload.py"],
            capture_output=True,
            text=True,
        )
    st.code(result.stdout + result.stderr)
import os
import shutil
import time
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

# --- GLOBAL HISTORY for Undo ---
history = []

# --- 1. Folder Scanner ---
def scan_folder(path):
    files = []
    for f in os.listdir(path):
        full = os.path.join(path, f)
        if os.path.isfile(full):
            files.append({
                'name': f,
                'path': full,
                'type': f.split('.')[-1],
                'size': os.path.getsize(full),
                'created': time.ctime(os.path.getctime(full))
            })
    return files

# --- 2. Rule Engine + File Organizer ---
def apply_rules(files, base):
    for f in files:
        if f['type'].lower() in ['jpg','png','jpeg']:
            target = os.path.join(base,'Images')
        elif f['type'].lower() in ['pdf','docx','txt']:
            target = os.path.join(base,'Documents')
        elif f['type'].lower() in ['mp4','avi','mkv']:
            target = os.path.join(base,'Videos')
        else:
            target = os.path.join(base,'Others')
        os.makedirs(target, exist_ok=True)
        dest = os.path.join(target,f['name'])
        shutil.move(f['path'], dest)
        history.append((dest,f['path']))

# --- 3. Undo Feature ---
def undo():
    for dest,src in reversed(history):
        shutil.move(dest,src)
    history.clear()

# --- 4. Analytics Dashboard ---
def show_analytics(files):
    df = pd.DataFrame(files)
    st.subheader("File Type Distribution")
    st.bar_chart(df['type'].value_counts())
    st.write("📦 Total Storage Used:", round(df['size'].sum()/1e6,2),"MB")
    st.write("📂 Largest File:", df.loc[df['size'].idxmax(),'name'])

# --- STREAMLIT UI ---
st.set_page_config(page_title="Smart File Organizer", layout="wide")
st.title("📁 Smart File Organizer")

folder = st.text_input("Enter folder path to organize:", "Downloads")

if st.button("Scan Folder"):
    files = scan_folder(folder)
    st.session_state['files'] = files
    st.write(pd.DataFrame(files))

if 'files' in st.session_state:
    if st.button("Organize Files"):
        apply_rules(st.session_state['files'], folder)
        st.success("✅ Files Organized Successfully!")

    if st.button("Undo Last Operation"):
        undo()
        st.warning("↩️ Undo Completed!")

    if st.button("Show Analytics"):
        show_analytics(st.session_state['files'])

# Low Disk Space Setup (Windows)

## Problem

`pip install` fails with:

```text
OSError: [Errno 28] No space left on device
```

Usually **C: drive** is full (pip cache + TEMP), even if project is on **D:**.

## Quick fixes (in order)

### 1. Free space on C:

- Disk Cleanup (`cleanmgr`) → Temp files, Recycle Bin
- Delete old `.venv` folders in other projects
- `pip cache purge` (if pip works globally)

### 2. Install using D: for cache/temp

```powershell
cd "D:\Business Data Formatter & Report Generator"
.\scripts\install_low_disk.ps1
```

### 3. Run app (always use `python -m`)

```powershell
.venv\Scripts\activate
python -m streamlit run streamlit_app.py
```

### 4. Zero local install — Streamlit Cloud

Push repo to GitHub → [share.streamlit.io](https://share.streamlit.io) → Main file: `streamlit_app.py`.  
No venv on laptop; **important source files stay on your PC** if you only upload via browser when needed.

## Protect important data

- Keep original Excel/CSV **outside** the project folder (e.g. `D:\MyBusinessData\`)
- App copies processed files to `output/` — that folder can be deleted to save space
- Do not delete your only copy of source files

## Approximate space needed

| Item | Size |
|------|------|
| Full `.venv` | ~800 MB – 1.2 GB |
| pip cache (can purge) | 200 MB – 2 GB+ |
| Docker (optional) | **Not needed** — skip |

## If install still fails

Use global Python (if Streamlit already installed):

```powershell
pip install --user streamlit pandas openpyxl matplotlib reportlab python-dotenv pyyaml pillow
cd "D:\Business Data Formatter & Report Generator"
python -m streamlit run streamlit_app.py
```

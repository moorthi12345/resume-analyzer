# Smart Resume Analyzer — Fixed & Redesigned

## Run
1. Open a terminal in this folder.
2. `python -m venv venv`
3. Windows: `venv\\Scripts\\activate`
4. `pip install -r requirements.txt`
5. `python app.py`
6. Open http://127.0.0.1:5000

### Important
The analyzer currently supports text-based PDFs. Scanned/image-only PDFs require OCR, which is intentionally reported instead of silently returning a wrong score.

## Main fixes
- Corrected broken `result.html` (it was actually a duplicate home page).
- Added the missing `updates.html`.
- Fixed static CSS loading.
- Flattened the broken nested `requirements.txt` path.
- Safer uploaded filenames and 5 MB limit.
- Better skill matching, including protection against false matches for `C`.
- Added validation and user-friendly errors.
- Added animated modern responsive UI.

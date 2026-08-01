# SocialSphere – Attractive Working Version

This version keeps the original attractive SocialSphere landing page and connects it to a complete FastAPI + SQLite backend.

## Features

- Signup and login with JWT authentication
- PBKDF2 password hashing compatible with Python 3.13
- SQLite database created automatically
- User profile and edit profile
- Profile image upload
- Create posts with image upload
- Like/unlike posts
- Comments
- Follow/unfollow users
- Search users
- Save/remove bookmarks
- Responsive dark glassmorphism interface

## Easiest way to run on Windows

1. Extract the ZIP.
2. Open the extracted `SocialSphere-ATTRACTIVE-working` folder.
3. Double-click `install.bat` once.
4. Double-click `start.bat` whenever you want to run the project.
5. Open `http://127.0.0.1:8000`.

Do not use VS Code **Go Live** for this project.

## Run from the VS Code terminal

```powershell
python -m venv .venv
& ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
& ".\.venv\Scripts\python.exe" -m uvicorn app.main:app --reload
```

Pages:

- Home: `http://127.0.0.1:8000`
- Signup: `http://127.0.0.1:8000/signup`
- Login: `http://127.0.0.1:8000/login`
- Feed: `http://127.0.0.1:8000/feed`
- API docs: `http://127.0.0.1:8000/docs`

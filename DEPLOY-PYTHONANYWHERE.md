# PythonAnywhere deployment for Punith030

The app is not published by creating these files. Use the exact username, hostname and Python version shown in your PythonAnywhere dashboard. Python 3.12+ is required.

1. Upload `SignalLab.zip` in Files. In a Bash console run `unzip -n SignalLab.zip`. The archive excludes local users, credentials, sessions and runtime databases. This creates a fresh online workspace; your local data stays on your computer.
2. Create a virtual environment: `python3.13 -m venv ~/signallab-venv` (use an available Python 3.12+ version). Run `~/signallab-venv/bin/pip install -r ~/SignalLab/requirements.txt`.
3. Create `~/SignalLab/.env` privately using the Files editor:

```ini
SIGNALLAB_PUBLIC_HOST=punith030.pythonanywhere.com
EMAIL_TRANSPORT=brevo_api
BREVO_API_KEY=PASTE_YOUR_BREVO_API_KEY_HERE
SMTP_FROM=SignalLab <YOUR_VERIFIED_SENDER_EMAIL>
COOKIE_SECURE=true
```

The API key is created under Brevo SMTP & API → API Keys. The existing SMTP key cannot be used here. Do not paste keys in chats, screenshots, source archives or a public repository.

4. In Web → Add a new web app, choose Manual configuration and the same Python version. Set virtualenv to `/home/Punith030/signallab-venv`. Use the exact home-directory casing displayed by PythonAnywhere.
5. Replace the web app's WSGI configuration with:

```python
import sys
sys.path.insert(0, '/home/Punith030/SignalLab')
from wsgi import application
```

6. Enable Force HTTPS in the Web panel and reload. Do not add a static mapping for the project root or `data` directory. Visit the HTTPS URL and `/admin`.
7. Request an email OTP as `info.punith@gmail.com`, verify inbox delivery, sign in, create a saved experiment, reload the web app and verify the experiment remains. Check student permissions with a separate test account before sharing publicly.

Free-account web apps require renewal according to the expiry date in the dashboard (currently one month). Keep backups of the online SQLite database and key; never replace an existing online `data` folder with a fresh archive. Heavy training and evaluation share the free account's resource limits. Brevo can require approval of a new server IP; follow its security notification if email is rejected.

This WSGI entrypoint disables demo OTP and sets secure cookies and an exact trusted hostname. Local SMTP settings and the running local demo are not changed by this deployment guide.

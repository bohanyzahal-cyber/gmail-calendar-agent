# Google OAuth Setup (Client + Token)

One-time setup so the agent can reach Gmail + Calendar. The console UI is the
"Google Auth Platform" (2025+). Use a dedicated Gmail account if you can.

> **Security:** the files you produce here — `credentials.json` and `token.json`
> — are secrets and are git-ignored. **Never commit them.**

## 1. Project + enable APIs
1. In [console.cloud.google.com](https://console.cloud.google.com), create/select a project.
2. **☰ → APIs & Services → Library** → enable **Gmail API**.
3. Back to **Library** → enable **Google Calendar API**.

> Google now enforces 2-Step Verification for Cloud accounts. If you see
> "Google Cloud access blocked", turn on 2SV in your Google Account security
> settings, then refresh.

## 2. Consent screen
**☰ → APIs & Services → OAuth consent screen → Get started**:
- App name + your support email → **Next**
- Audience: **External** → **Next**
- Contact email → **Next** → agree → **Create**

## 3. Test user (critical)
**Google Auth Platform → Audience → Test users → + Add users** → add your own
Gmail address → **Save**. (Without this you get "Access blocked".)

## 4. Scopes
**Google Auth Platform → Data access → Add or Remove Scopes → Manually add scopes**, paste:
```
https://www.googleapis.com/auth/gmail.modify
https://www.googleapis.com/auth/calendar
```
→ **Add to table → Update → Save**. (`gmail.modify` can draft but **cannot send**.)

## 5. Desktop client → credentials.json
**Google Auth Platform → Clients → + Create client** → Application type
**Desktop app** → **Create** → **Download JSON**. Rename it to `credentials.json`
and place it in the project root.

## 6. Verify
```bash
uv sync
uv run verify_google_auth.py
```
A browser opens. Choose your account → **Advanced → Go to <app> (unsafe)** →
allow both permissions. On success you get a Gmail **draft** + a **calendar
event**, and `token.json` is created.

## Troubleshooting
| Symptom | Fix |
|---|---|
| Access blocked: app isn't verified | Add yourself as a Test user (step 3); on the consent screen use Advanced → Go to … |
| redirect_uri_mismatch / invalid_client | The client isn't a **Desktop** client, or wrong `credentials.json` — recreate it |
| insufficient authentication scopes | Re-add both scopes (step 4), delete `token.json`, run again |
| Changed scopes | Always delete `token.json` and re-run to re-consent |

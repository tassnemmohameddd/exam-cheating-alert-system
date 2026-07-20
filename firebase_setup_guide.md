# Firebase Setup Guide (Firestore + Storage)

## 1. Create a Firebase project
1. Go to https://console.firebase.google.com
2. **Add project** -> name it e.g. `exam-cheating-system` -> follow the steps
   (you can skip Google Analytics if you don't need it)

## 2. Enable Firestore Database
1. In the sidebar: **Build -> Firestore Database**
2. **Create database** -> choose **Start in test mode** (fine for development -
   switch to real security rules later before any production/public use)
3. Pick a nearby location (e.g. `eur3` or `me-west1`)

## 3. Enable Storage (optional - requires the paid Blaze plan)
1. In the sidebar: **Build -> Storage**
2. **Get started** -> **Start in test mode**
3. Note the bucket name (usually looks like: `exam-cheating-system.appspot.com`)
4. If you don't want to upgrade to Blaze, that's fine - just skip this step.
   The app will still log every alert to Firestore, and screenshots stay
   saved locally.

## 4. Create a Service Account (so Python can access Firebase)
1. In the sidebar: **⚙️ Project Settings -> Service accounts**
2. Click **Generate new private key** -> a JSON file downloads
3. Rename the file to: `firebase_service_account.json`
4. Place it in the **project root** (`exam_cheating_alert_system/firebase_service_account.json`)
   > ⚠️ This file contains sensitive credentials - never commit it to GitHub
   > or share it publicly. It's already excluded via `.gitignore`.

## 5. Update the project settings
Open `desktop_app/config.py` and update:
```python
FIREBASE_STORAGE_BUCKET = "exam-cheating-system.appspot.com"  # your bucket name
```

## 6. Verify everything works
Run the app (`python desktop_app/main.py`) and check the top bar for:
`Firebase connected`

If it says `Firebase offline (local only)` instead, check:
- The JSON file's path (must be exactly in the project root)
- The storage bucket name
- Your internet connection

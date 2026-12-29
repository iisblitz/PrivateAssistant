# Daily Tracker (Android)

Native Android app (Capacitor 8, Android 8+, built for Android 16) wrapping the Daily Tracker web app,
with background reminders and Health Connect sync. Package name: `app.dailytracker`.
Works fully offline.

## 1. Move your data first (only if you used the web version)
1. Open the web version > Settings > **Backup and move data** > **Export backup**.
2. Press **Copy text** and send it to yourself (email, notes app, messaging).
3. After installing the Android app: Settings > Backup and move data, paste into the box, press **Restore from text**.
   Restoring replaces whatever is in the app, so do it once, right after installing.

## 2. Build the APK (pick one)

### A. GitHub Actions (no tools to install, about 10 minutes)
1. Create a free GitHub account and a **private** repository.
2. Upload this whole folder to it, keeping the folder structure. The easiest way is GitHub Desktop
   ("Add local repository", then Publish). The folder `.github/workflows` must be included.
   If you upload through the website and `.github` is missing, use Add file > Create new file, type the name
   `.github/workflows/build.yml`, and paste the contents of that file from this project.
3. In the repository open the **Actions** tab > **Build APK** > **Run workflow** (it also runs on every push).
4. When it finishes (about 5 minutes), open the run and download the artifact **daily-tracker-debug-apk**.
   Unzip it to get `app-debug.apk`.

### B. Android Studio (on a computer)
1. Install Node 22+ and Android Studio.
2. In this folder run: `npm install` then `npm run sync`.
3. Open the `android/` folder in Android Studio, wait for Gradle to sync, then Build > Build APK(s).
   The file is `android/app/build/outputs/apk/debug/app-debug.apk`.

## 3. Install on the phone
1. Copy `app-debug.apk` to the phone (USB, Drive, email, Telegram).
2. Open it from the Files app. Android asks to allow installs from that app: allow it.
3. If Play Protect warns about an unknown app, choose **Install anyway** (it is your own build).
4. Open **Daily Tracker**. Allow notifications when asked.

## 4. First-run setup (2 minutes)
1. **Settings > Phone integration**: tap **Enable reminders**, then **Exact alarms** and allow it.
2. Tap **Connect Health Connect** and grant the data types you want. Android 14 and later has it built in.
3. In Android settings > Apps > Daily Tracker > Battery, choose **Unrestricted** (some phones, Ulefone included,
   stop background apps aggressively, which delays reminders).
4. **Settings > Basal metabolism**: enter height and birth date.
5. Health Connect only holds what other apps write to it. In GloryFitPro and FatSecret look for a
   Health Connect sharing option. If one is missing, enter values by hand.

## Updating later
Build a new APK the same way and install it over the old one. Data is kept because every build is signed with the
key in `android/app/debug.keystore`. Keep that file. Export a backup first anyway.
To regenerate the web layer from a newer web app file: `python3 tools/adapt.py path/to/fit-tracker.html`,
then `npm run sync`.

## What syncs from Health Connect (read only)
Steps, distance, calories burned, weight (first reading before noon = morning, last after 16:00 = evening),
sleep, and nutrition or water if present. With "Active only" selected in Basal metabolism, active calories are read
and basal is added automatically. Steps, distance and calories are overwritten for today and yesterday; other
fields are only filled when empty.

## Notices
Includes body-muscles (Apache-2.0), Inter font (SIL OFL), Capacitor (MIT), @capacitor/local-notifications and share (MIT),
@capgo/capacitor-health (MPL-2.0).

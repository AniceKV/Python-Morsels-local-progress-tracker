# Python Morsels Local Progress Tracker

An interactive local dashboard to track, search, filter, and directly launch Python Morsels exercises.

## Features
* **Interactive UI**: Progress bar and statistics breakdown by difficulty level.
* **Search & Filters**: Filter by difficulty, progress status, and search query or tags.
* **Notes**: Collapsible personal notes drawer that auto-saves your progress.
* **Direct Redirects**: Link buttons to launch exercises directly on Python Morsels.

## How to Use
1. Start the local server:
   ```bash
   python application/app.py
   ```
2. Open **`http://localhost:8000/`** in your browser.

## Direct Links (Redirector)
Direct launch links for all 292 exercises are **pre-populated** out-of-the-box. You only need to be logged in to your account at Python Morsels in your browser.

If you want to update or scrape new links in the future:
1. Run the console export script (visible under the **Setup Redirects ⚙️** panel in the app UI) on Python Morsels.
2. Paste the output JSON into **`application/exercise_links.json`**.
3. Clean and normalize the database:
   ```bash
   python application/clean_links.py
   ```

## Reset Progress
* To completely reset your solved status and hint notes, delete **`application/solved_status.json`**.

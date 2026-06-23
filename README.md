# Python Morsels Local Progress Tracker & Redirector

An interactive local dashboard designed to track, search, filter, and directly launch Python Morsels exercises. 

This application provides a premium dark-themed single-page interface to view your learning progress, make personal hint notes, filter exercises by multiple tags, and immediately redirect to your Python Morsels assignments.

---

## Key Features

* **Interactive Progress Analytics**: High-contrast overall progress bar and breakdown statistics for each difficulty level (New, Novice, Mixed, Intermediate, Advanced).
* **Robust Multi-Tag Filtering**: Filter questions by difficulty badges, progress status (Solved vs Unsolved), search queries (matching title or tags), and multi-selection of tags.
* **collapsible Hint Notes**: Write personal hint notes on any card which auto-save in the background as you type.
* **Direct Exercise Redirector**: Open the Python Morsels assignment page directly from each card.
* **Fuzzy Normalized Mapping**: Redirect lookups automatically normalize spacing, underscores, hyphens, and casing to robustly link questions.
* **Google Search Fallback**: For questions without mapped links, the app falls back to a targeted Google Search (`site:pythonmorsels.com/exercises/ "[exercise_name]"`) which reliably locations the link as the top search result.

---

## Project Structure

* **`application/app.py`**: Zero-dependency Python HTTP backend server and REST API handler.
* **`application/index.html`**: Premium single-page glassmorphic user interface.
* **`application/question_tags.csv`**: Database of questions, difficulty levels, and tags.
* **`application/solved_status.json`**: Persistent storage for your checked solved states and personal notes.
* **`application/exercise_links.json`**: Database containing resolved direct URL mappings.
* **`application/clean_links.py`**: A utility script to process, deduplicate, filter, and normalize raw scraped links.

---

## Getting Started

### 1. Run the Application
Start the local server by running:
```bash
python application/app.py
```
This will automatically launch the tracker in your default web browser at **`http://localhost:8000/`**.

### 2. Resetting Your Progress
Your solved states and personal notes are kept entirely local inside `application/solved_status.json`.
* To completely reset your progress, simply **delete `application/solved_status.json`** or replace its contents with `{}`.

---

## Enabling Direct Redirect Links (Setup Mappings)

Python Morsels exercises are private and sit behind authentication. To open exercises directly from this app (rather than falling back to Google Search), you can export the links database using one of two methods:

### Method A: Auto-parse Exercises Page
1. Log in to the [Python Morsels Exercises List](https://www.pythonmorsels.com/exercises/).
2. Save the page source (`Ctrl + S` or `Cmd + S` in your browser) as **`exercises.html`**.
3. Move `exercises.html` into the **`application/`** folder.
4. Restart the server to automatically extract all links into `exercise_links.json`.

### Method B: Browser Console Export
1. Log in and open the [Python Morsels Exercises List](https://www.pythonmorsels.com/exercises/).
2. Open your browser console (`F12`) and run the following script:
   ```javascript
   const links={};
   document.querySelectorAll('a[href*="/exercises/"]').forEach(a=>{
     const t=a.textContent.trim();
     const h=a.getAttribute('href');
     if(t && h && !h.endsWith('/exercises/')) {
       links[t]=new URL(h, window.location.origin).href;
     }
   });
   console.log(JSON.stringify(links, null, 2));
   ```
3. Copy the printed JSON output.
4. Paste the JSON directly into **`application/exercise_links.json`**.
5. Clean the raw JSON mapping by running the cleanup script:
   ```bash
   python application/clean_links.py
   ```
6. Refresh the page on your browser to see **Open Exercise ↗** links!

---

## Requirements
* Python 3.x (Standard library only; no external package dependencies).

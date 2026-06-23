import os
import csv
import json
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, 'question_tags.csv')
LINKS_PATH = os.path.join(BASE_DIR, 'exercise_links.json')

def clean_links():
    # 1. Load valid question names from CSV
    valid_names = set()
    if os.path.exists(CSV_PATH):
        with open(CSV_PATH, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            try:
                next(reader)  # skip header
            except StopIteration:
                pass
            for row in reader:
                if row and len(row) > 1:
                    valid_names.add(row[1].strip())
    
    print(f"Loaded {len(valid_names)} valid question names from CSV.")

    # 2. Load scraped links
    scraped_links = {}
    if os.path.exists(LINKS_PATH):
        try:
            with open(LINKS_PATH, 'r', encoding='utf-8') as f:
                scraped_links = json.load(f)
        except Exception as e:
            print(f"Error reading JSON: {e}")
            return
            
    print(f"Loaded {len(scraped_links)} raw scraped links.")

    # Normalize helper for comparison
    def normalize(name):
        # Remove mini/redux/part tags if they cause misalignment, and clean symbols
        n = name.replace('\n', ' ')
        n = re.sub(r'\s+', ' ', n)
        return re.sub(r'[\s_\-]+', ' ', n.strip().lower())

    normalized_valid = {normalize(name): name for name in valid_names}

    # 3. Process and group names by resolved URLs (deduping description text)
    url_to_names = {}
    for key, url in scraped_links.items():
        # Look for 32-hex character UUID in URL
        match = re.search(r'/exercises/([a-f0-9]{32})/?$', url.strip().lower())
        if not match:
            continue
            
        clean_url = f"https://www.pythonmorsels.com/exercises/{match.group(1)}/"
        if clean_url not in url_to_names:
            url_to_names[clean_url] = []
        url_to_names[clean_url].append(key.strip())

    # 4. Resolve the best name for each URL
    cleaned_mappings = {}
    unmatched_urls = []
    
    for url, names in url_to_names.items():
        best_name = None
        
        # Phase 1: Try to find direct normalized match from names list
        for name in names:
            norm_name = normalize(name)
            if norm_name in normalized_valid:
                best_name = normalized_valid[norm_name]
                break
                
        # Phase 2: Fuzzy matching normalized substring comparison
        if not best_name:
            for name in names:
                norm_name = normalize(name)
                for v_norm, v_orig in normalized_valid.items():
                    if norm_name == v_norm or (len(norm_name) > 3 and norm_name in v_norm) or (len(v_norm) > 3 and v_norm in norm_name):
                        best_name = v_orig
                        break
                if best_name:
                    break
                    
        # Phase 3: Fallback if no matching question is in question_tags.csv
        if best_name:
            cleaned_mappings[best_name] = url
        else:
            # Choose the shortest key representing this exercise (usually the codename)
            shortest_name = min(names, key=len)
            shortest_name = re.sub(r'\s+', ' ', shortest_name.replace('\n', ' ')).strip()
            # Skip generic labels
            if shortest_name.lower() not in ("preview", "view", "exercise vault", "exercise paths", "my assignments", "check out the next recommended exercise"):
                cleaned_mappings[shortest_name] = url
            else:
                unmatched_urls.append((names, url))

    # Sort dictionary keys for clean layout
    sorted_mappings = dict(sorted(cleaned_mappings.items(), key=lambda item: item[0].lower()))

    # Write cleaned links back
    with open(LINKS_PATH, 'w', encoding='utf-8') as f:
        json.dump(sorted_mappings, f, indent=2, ensure_ascii=False)
        
    print(f"Cleaned links saved to {LINKS_PATH}. Count: {len(sorted_mappings)}")
    print(f"Discarded {len(unmatched_urls)} non-question items.")

if __name__ == '__main__':
    clean_links()

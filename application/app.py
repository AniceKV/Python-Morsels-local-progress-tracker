import os
import csv
import json
import re
import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, 'question_tags.csv')
STATE_PATH = os.path.join(BASE_DIR, 'solved_status.json')
LINKS_PATH = os.path.join(BASE_DIR, 'exercise_links.json')
HTML_PATH = os.path.join(BASE_DIR, 'exercises.html')

def parse_exercises_html():
    links = {}
    if os.path.exists(LINKS_PATH):
        try:
            with open(LINKS_PATH, 'r', encoding='utf-8') as f:
                links = json.load(f)
        except Exception:
            pass
            
    if os.path.exists(HTML_PATH):
        try:
            with open(HTML_PATH, 'r', encoding='utf-8') as f:
                html_content = f.read()
            
            # Regex to find links like /exercises/fc0b767708ca485e89464ccb1579ec90/
            pattern = re.compile(
                r'<a\s+[^>]*href=["\'](?:https://www\.pythonmorsels\.com)?/exercises/([a-f0-9]{32})/?["\'][^>]*>(.*?)</a>',
                re.DOTALL | re.IGNORECASE
            )
            
            matches = pattern.findall(html_content)
            found_any = False
            for uuid, text in matches:
                clean_text = re.sub(r'<[^>]+>', '', text).strip()
                if clean_text:
                    # Map the question name to its link
                    links[clean_text] = f"https://www.pythonmorsels.com/exercises/{uuid}/"
                    found_any = True
            
            if found_any:
                with open(LINKS_PATH, 'w', encoding='utf-8') as f:
                    json.dump(links, f, indent=2, ensure_ascii=False)
                print(f"Parsed {len(links)} links from exercises.html successfully.")
        except Exception as e:
            print(f"Error parsing exercises.html: {e}")

def load_links():
    if os.path.exists(LINKS_PATH):
        try:
            with open(LINKS_PATH, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def load_state():
    if os.path.exists(STATE_PATH):
        try:
            with open(STATE_PATH, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def save_state(state):
    try:
        with open(STATE_PATH, 'w', encoding='utf-8') as f:
            json.dump(state, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"Error saving state: {e}")

def get_questions_data():
    if not os.path.exists(CSV_PATH):
        return {"questions": [], "tags": [], "error": f"'{CSV_PATH}' not found. Please verify the file exists."}
    
    state = load_state()
    links = load_links()
    questions = []
    all_tags_set = set()
    
    with open(CSV_PATH, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        try:
            header = next(reader)
        except StopIteration:
            return {"questions": [], "tags": []}
            
        # Columns in question_tags.csv:
        # column 0: row index
        # column 1: "questions"
        # column 2: "level"
        # column 3+: boolean columns for each tag
        tags_headers = header[3:]
        
        for row in reader:
            if not row or len(row) < 3:
                continue
            q_id = row[0]
            q_name = row[1]
            q_level = row[2]
            
            # Extract tags that are True
            q_tags = []
            for i, val in enumerate(row[3:]):
                if i < len(tags_headers) and val.strip().lower() == 'true':
                    tag_name = tags_headers[i]
                    q_tags.append(tag_name)
                    all_tags_set.add(tag_name)
                    
            q_state = state.get(q_name, {})
            
            q_link = links.get(q_name)
            if not q_link:
                # Fuzzy match normalizing spaces, underscores, hyphens and casing
                q_norm = re.sub(r'[\s_\-]+', ' ', q_name.strip().lower())
                q_link = next((url for name, url in links.items() if re.sub(r'[\s_\-]+', ' ', name.strip().lower()) == q_norm), None)
                
            questions.append({
                "id": q_id,
                "name": q_name,
                "level": q_level,
                "tags": q_tags,
                "solved": q_state.get("solved", False),
                "note": q_state.get("note", ""),
                "link": q_link
            })
            
    return {
        "questions": questions,
        "tags": sorted(list(all_tags_set))
    }

class RequestHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Suppress logging in the console to keep output clean unless it's an error
        pass
        
    def do_GET(self):
        if self.path == '/' or self.path == '/index.html':
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            
            html_path = os.path.join(BASE_DIR, 'index.html')
            if os.path.exists(html_path):
                with open(html_path, 'r', encoding='utf-8') as f:
                    self.wfile.write(f.read().encode('utf-8'))
            else:
                self.wfile.write(b"<h1>index.html not found!</h1>")
                
        elif self.path == '/api/questions':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            data = get_questions_data()
            self.wfile.write(json.dumps(data).encode('utf-8'))
            
        else:
            self.send_error(404, "File not found")
            
    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length).decode('utf-8')
        
        try:
            payload = json.loads(post_data)
        except Exception:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b'{"error": "Invalid JSON"}')
            return
            
        if self.path == '/api/toggle-solved':
            name = payload.get('name')
            solved = payload.get('solved', False)
            if not name:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b'{"error": "Question name required"}')
                return
                
            state = load_state()
            if name not in state:
                state[name] = {}
            state[name]['solved'] = solved
            save_state(state)
            
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"success": True, "name": name, "solved": solved}).encode('utf-8'))
            
        elif self.path == '/api/save-note':
            name = payload.get('name')
            note = payload.get('note', '')
            if not name:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b'{"error": "Question name required"}')
                return
                
            state = load_state()
            if name not in state:
                state[name] = {}
            state[name]['note'] = note
            save_state(state)
            
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"success": True, "name": name, "note": note}).encode('utf-8'))
            
        else:
            self.send_error(404, "API endpoint not found")
            
    def do_OPTIONS(self):
        # Support CORS preflight requests
        self.send_response(204)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

def run(port=8000):
    server_address = ('127.0.0.1', port)
    httpd = HTTPServer(server_address, RequestHandler)
    print(f"PythonMorsels Tracker server running at: http://127.0.0.1:{port}/")
    webbrowser.open(f"http://127.0.0.1:{port}/")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server.")
        httpd.server_close()

if __name__ == '__main__':
    parse_exercises_html()
    run()

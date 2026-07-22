import os
import json
import urllib.request
import urllib.error
from http.server import SimpleHTTPRequestHandler, HTTPServer
import socketserver

PORT = 8502
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "frontend")

def get_codebase_context(project_root):
    files_to_read = [
        "README.md",
        "chatbot_app.py",
        "semantic_matcher.py",
        "db_setup.py",
        "verify_setup.py",
        "descriptions.json"
    ]
    
    context_parts = []
    
    for filename in files_to_read:
        file_path = os.path.join(project_root, filename)
        if os.path.exists(file_path):
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                context_parts.append(f"--- START FILE: {filename} ---\n{content}\n--- END FILE: {filename} ---\n")
            except Exception as e:
                context_parts.append(f"--- FILE: {filename} (Error reading: {e}) ---\n")
                
    # Read queries
    queries_dir = os.path.join(project_root, "queries")
    if os.path.exists(queries_dir):
        for q_file in sorted(os.listdir(queries_dir)):
            if q_file.endswith(".sql"):
                file_path = os.path.join(queries_dir, q_file)
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        content = f.read()
                    context_parts.append(f"--- START FILE: queries/{q_file} ---\n{content}\n--- END FILE: queries/{q_file} ---\n")
                except Exception as e:
                    context_parts.append(f"--- FILE: queries/{q_file} (Error reading: {e}) ---\n")
                    
    return "\n".join(context_parts)

class InterviewPrepHandler(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        if path.startswith("/api/"):
            return ""
        
        path_only = path.split('?')[0].split('#')[0]
        if path_only == "/" or path_only == "":
            path_only = "/index.html"
            
        return os.path.join(FRONTEND_DIR, path_only.lstrip("/"))

    def do_GET(self):
        if self.path == "/api/codebase":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            
            files_info = []
            files_to_check = [
                "README.md",
                "chatbot_app.py",
                "semantic_matcher.py",
                "db_setup.py",
                "verify_setup.py",
                "descriptions.json"
            ]
            for f_name in files_to_check:
                f_path = os.path.join(PROJECT_ROOT, f_name)
                if os.path.exists(f_path):
                    files_info.append({
                        "name": f_name,
                        "size": os.path.getsize(f_path),
                        "status": "loaded"
                    })
                else:
                    files_info.append({
                        "name": f_name,
                        "size": 0,
                        "status": "missing"
                    })
            
            queries_dir = os.path.join(PROJECT_ROOT, "queries")
            if os.path.exists(queries_dir):
                for q_file in sorted(os.listdir(queries_dir)):
                    if q_file.endswith(".sql"):
                        f_path = os.path.join(queries_dir, q_file)
                        files_info.append({
                            "name": f"queries/{q_file}",
                            "size": os.path.getsize(f_path),
                            "status": "loaded"
                        })
            
            self.wfile.write(json.dumps({"files": files_info}).encode('utf-8'))
            return
            
        super().do_GET()

    def do_POST(self):
        if self.path == "/api/chat":
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            try:
                data = json.loads(post_data.decode('utf-8'))
                message = data.get("message", "")
                history = data.get("history", [])
                api_key = data.get("apiKey", "")
                model = data.get("model", "gemini-1.5-flash")
                
                if not api_key:
                    api_key = os.environ.get("GEMINI_API_KEY", "")
                
                if not api_key:
                    self.send_error_response(400, "Gemini API Key is missing. Please configure it in the sidebar.")
                    return
                
                codebase_context = get_codebase_context(PROJECT_ROOT)
                
                system_instruction = (
                    "You are an expert technical interviewer and project advisor. You are helping the candidate prepare for an upcoming "
                    "software engineering interview about their project: 'Natural Language to SQL Chinook Music Chatbot'.\n\n"
                    "Below is the complete source code, queries, and documentation of the project.\n\n"
                    f"{codebase_context}\n\n"
                    "Use this codebase to answer any questions the user asks about the project. "
                    "Your goals:\n"
                    "1. Provide precise technical answers explaining the code, libraries, and design decisions (such as using local "
                    "TF-IDF search fallback to bypass Windows App Control DLL block, or using Gemini 1.5 to answer questions strictly grounded in query results).\n"
                    "2. Explain how to articulate these points clearly and concisely to an interviewer.\n"
                    "3. Suggest potential follow-up questions the interviewer might ask, and how to answer them.\n"
                    "4. Format your output in clean Markdown with appropriate syntax highlighting for code blocks.\n"
                    "5. Keep your tone professional, constructive, and encouraging."
                )
                
                contents = []
                for turn in history:
                    role = turn.get("role")
                    content_text = turn.get("content")
                    gemini_role = "user" if role == "user" else "model"
                    contents.append({
                        "role": gemini_role,
                        "parts": [{"text": content_text}]
                    })
                
                contents.append({
                    "role": "user",
                    "parts": [{"text": message}]
                })
                
                gemini_url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                
                payload = {
                    "contents": contents,
                    "systemInstruction": {
                        "parts": [{"text": system_instruction}]
                    }
                }
                
                req = urllib.request.Request(
                    gemini_url,
                    data=json.dumps(payload).encode('utf-8'),
                    headers={'Content-Type': 'application/json'}
                )
                
                try:
                    with urllib.request.urlopen(req) as response:
                        res_data = json.loads(response.read().decode('utf-8'))
                        
                    candidates = res_data.get("candidates", [])
                    if candidates:
                        content_obj = candidates[0].get("content", {})
                        parts = content_obj.get("parts", [])
                        if parts:
                            reply = parts[0].get("text", "")
                        else:
                            reply = "No response text was generated by the model."
                    else:
                        reply = "No response was generated by the model."
                        
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    self.wfile.write(json.dumps({"reply": reply}).encode('utf-8'))
                    
                except urllib.error.HTTPError as e:
                    err_msg = e.read().decode('utf-8')
                    try:
                        err_json = json.loads(err_msg)
                        error_details = err_json.get("error", {}).get("message", err_msg)
                    except:
                        error_details = err_msg
                    self.send_error_response(502, f"Gemini API Error: {error_details}")
                except Exception as e:
                    self.send_error_response(500, f"Error calling Gemini API: {str(e)}")
                    
            except Exception as e:
                self.send_error_response(400, f"Invalid request format: {str(e)}")
                
    def send_error_response(self, status_code, message):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"error": message}).encode('utf-8'))

class ThreadingHTTPServer(socketserver.ThreadingMixIn, HTTPServer):
    daemon_threads = True

def run():
    server_address = ('', PORT)
    httpd = ThreadingHTTPServer(server_address, InterviewPrepHandler)
    print(f"=== Interview Preparation App Server running on http://localhost:{PORT} ===")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        httpd.server_close()

if __name__ == "__main__":
    run()

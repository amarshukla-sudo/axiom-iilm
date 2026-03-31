# ============================================================
#  AXIOM — AI Teaching Agent v2.1
#  Developed by Dr. Amar Shukla
#  School of CSE & Engineering, IILM University, Gurugram
#  Fixed: Cookie/Session for Hugging Face Spaces
# ============================================================

import os, time, subprocess, tempfile, base64, re, secrets
from datetime import datetime, timedelta
from functools import wraps
from flask import (Flask, request, jsonify, redirect,
                   render_template_string, make_response)
import anthropic as _ant

app = Flask(__name__)

API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
PORT    = int(os.environ.get("PORT", 7860))

# Token store (in-memory)
ACTIVE_TOKENS = {}

USERS = {
    "admin":     {"password": "axiom@admin2025", "name": "Dr. Amar Shukla",    "class": "Faculty", "role": "admin"},
    "student1":  {"password": "iilm@1234",       "name": "Rahul Sharma",       "class": "CSE-A",   "role": "student"},
    "student2":  {"password": "iilm@1234",       "name": "Priya Singh",        "class": "CSE-A",   "role": "student"},
    "student3":  {"password": "iilm@1234",       "name": "Amit Kumar",         "class": "CSE-A",   "role": "student"},
    "student4":  {"password": "iilm@1234",       "name": "Neha Gupta",         "class": "CSE-A",   "role": "student"},
    "student5":  {"password": "iilm@1234",       "name": "Rohan Verma",        "class": "CSE-A",   "role": "student"},
    "student6":  {"password": "iilm@1234",       "name": "Ananya Mishra",      "class": "CSE-A",   "role": "student"},
    "student7":  {"password": "iilm@1234",       "name": "Deepak Joshi",       "class": "CSE-A",   "role": "student"},
    "student8":  {"password": "iilm@1234",       "name": "Kavya Tiwari",       "class": "CSE-A",   "role": "student"},
    "student9":  {"password": "iilm@1234",       "name": "Shubham Yadav",      "class": "CSE-A",   "role": "student"},
    "student10": {"password": "iilm@1234",       "name": "Pooja Pandey",       "class": "CSE-A",   "role": "student"},
    "student11": {"password": "iilm@1234",       "name": "Arjun Khanna",       "class": "CSE-B",   "role": "student"},
    "student12": {"password": "iilm@1234",       "name": "Ritu Agarwal",       "class": "CSE-B",   "role": "student"},
    "student13": {"password": "iilm@1234",       "name": "Vikram Bhatia",      "class": "CSE-B",   "role": "student"},
    "student14": {"password": "iilm@1234",       "name": "Simran Kaur",        "class": "CSE-B",   "role": "student"},
    "student15": {"password": "iilm@1234",       "name": "Manish Saxena",      "class": "CSE-B",   "role": "student"},
    "student16": {"password": "iilm@1234",       "name": "Divya Rajput",       "class": "CSE-B",   "role": "student"},
    "student17": {"password": "iilm@1234",       "name": "Kartik Dubey",       "class": "CSE-B",   "role": "student"},
    "student18": {"password": "iilm@1234",       "name": "Megha Srivastava",   "class": "CSE-B",   "role": "student"},
    "student19": {"password": "iilm@1234",       "name": "Nikhil Chandra",     "class": "CSE-B",   "role": "student"},
    "student20": {"password": "iilm@1234",       "name": "Sneha Tripathi",     "class": "CSE-B",   "role": "student"},
}

def create_token(username):
    token = secrets.token_hex(32)
    ACTIVE_TOKENS[token] = {
        "username": username,
        "name":     USERS[username]["name"],
        "class":    USERS[username]["class"],
        "role":     USERS[username]["role"],
        "expires":  datetime.now() + timedelta(hours=8)
    }
    return token

def get_user(token):
    if not token or token not in ACTIVE_TOKENS:
        return None
    d = ACTIVE_TOKENS[token]
    if datetime.now() > d["expires"]:
        del ACTIVE_TOKENS[token]
        return None
    return d

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.cookies.get("axiom_token")
        user  = get_user(token)
        if not user:
            return redirect("/login")
        request.current_user = user
        return f(*args, **kwargs)
    return decorated

def check_auth():
    return get_user(request.cookies.get("axiom_token"))

LOGIN_HTML = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>AXIOM Login</title>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@1,9..144,800&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box;margin:0;padding:0}
html,body{height:100%;font-family:"Plus Jakarta Sans",sans-serif}
body{background:linear-gradient(135deg,#0F1B2D 0%,#1A2F4A 60%,#0F1B2D 100%);display:flex;align-items:center;justify-content:center;min-height:100vh}
body::before{content:"";position:fixed;top:-30%;left:-20%;width:60%;height:70%;border-radius:50%;background:radial-gradient(circle,rgba(217,119,87,.12),transparent 65%);pointer-events:none}
.card{background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.1);border-radius:22px;padding:42px 38px 34px;width:100%;max-width:410px;backdrop-filter:blur(24px);box-shadow:0 32px 80px rgba(0,0,0,.5);position:relative;z-index:1}
.logo{text-align:center;margin-bottom:26px}
.logo-icon{width:62px;height:62px;border-radius:17px;background:linear-gradient(135deg,#D97757,#C06845);display:inline-flex;align-items:center;justify-content:center;font-size:28px;margin-bottom:13px;box-shadow:0 8px 28px rgba(217,119,87,.4)}
.logo-title{font-family:"Fraunces",serif;font-style:italic;font-size:2.6rem;font-weight:800;color:#fff;letter-spacing:3px}
.logo-sub{font-size:.72rem;color:rgba(255,255,255,.4);margin-top:5px;line-height:1.6}
.logo-dev{font-size:.72rem;color:#F0A882;margin-top:4px;font-weight:600}
.divider{height:1px;background:rgba(255,255,255,.08);margin:18px 0}
label{display:block;font-size:.7rem;font-weight:700;color:rgba(255,255,255,.45);letter-spacing:1.2px;text-transform:uppercase;margin-bottom:6px}
.field{margin-bottom:15px}
input{width:100%;background:rgba(255,255,255,.07);border:1.5px solid rgba(255,255,255,.1);border-radius:11px;color:#fff;font-family:"Plus Jakarta Sans",sans-serif;font-size:.95rem;padding:13px 15px;outline:none;transition:all .2s}
input:focus{border-color:#D97757;background:rgba(255,255,255,.1);box-shadow:0 0 0 3px rgba(217,119,87,.2)}
input::placeholder{color:rgba(255,255,255,.2)}
.btn{width:100%;background:linear-gradient(135deg,#D97757,#C06845);border:none;border-radius:11px;color:#fff;font-family:"Plus Jakarta Sans",sans-serif;font-size:1rem;font-weight:700;padding:14px;cursor:pointer;transition:all .25s;margin-top:6px;box-shadow:0 4px 18px rgba(217,119,87,.4)}
.btn:hover{transform:translateY(-2px);box-shadow:0 8px 28px rgba(217,119,87,.45)}
.err{background:rgba(220,38,38,.12);border:1px solid rgba(220,38,38,.25);border-radius:9px;padding:10px 14px;color:#FCA5A5;font-size:.84rem;margin-bottom:14px;display:ERRORDISPLAY;align-items:center;gap:8px}
.hint{text-align:center;font-size:.7rem;color:rgba(255,255,255,.25);margin-top:16px;line-height:1.8}
.hint b{color:rgba(255,255,255,.4)}
</style>
</head>
<body>
<div class="card">
  <div class="logo">
    <div class="logo-icon">&#129504;</div>
    <div class="logo-title">AXIOM</div>
    <div class="logo-sub">Adaptive eXpert Intelligence for Optimized Mentoring</div>
    <div class="logo-dev">Developed by Dr. Amar Shukla</div>
  </div>
  <div class="divider"></div>
  <form method="POST" action="/login">
    <div class="err">&#9888;&#65039; &nbsp;ERRORMSG</div>
    <div class="field">
      <label>Username / Roll No.</label>
      <input type="text" name="username" placeholder="e.g. student1 or admin" value="USERVAL" required autofocus autocomplete="username">
    </div>
    <div class="field">
      <label>Password</label>
      <input type="password" name="password" placeholder="Enter your password" required autocomplete="current-password">
    </div>
    <button class="btn" type="submit">Login to AXIOM &#8594;</button>
  </form>
  <div class="hint">School of Computer Science &amp; Engineering<br><b>IILM University, Gurugram</b><br>Contact faculty for login credentials</div>
</div>
<script>document.querySelector("form").onsubmit=function(){var b=document.querySelector(".btn");b.textContent="Signing in...";b.disabled=true};</script>
</body>
</html>'''

@app.route('/login', methods=['GET','POST'])
def login_page():
    token = request.cookies.get("axiom_token")
    if get_user(token):
        return redirect("/")
    error = ""; username = ""
    if request.method == 'POST':
        username = request.form.get("username","").strip().lower()
        password = request.form.get("password","").strip()
        if username in USERS and USERS[username]["password"] == password:
            token = create_token(username)
            resp  = make_response(redirect("/"))
            resp.set_cookie("axiom_token", token, max_age=8*3600,
                            httponly=True, secure=True, samesite="None")
            return resp
        error = "Invalid username or password. Please try again."
    html = LOGIN_HTML\
        .replace("ERRORMSG", error)\
        .replace("USERVAL", username)\
        .replace("ERRORDISPLAY", "flex" if error else "none")
    return html

@app.route('/logout')
def logout():
    token = request.cookies.get("axiom_token")
    if token and token in ACTIVE_TOKENS:
        del ACTIVE_TOKENS[token]
    resp = make_response(redirect("/login"))
    resp.set_cookie("axiom_token","",expires=0,secure=True,samesite="None")
    return resp

@app.route('/')
@login_required
def home():
    user = request.current_user
    with open('axiom_ui.html', encoding='utf-8') as f:
        html = f.read()
    user_html = f"""<style>
    .user-pill{{display:flex;align-items:center;gap:8px;background:rgba(217,119,87,.1);border:1px solid rgba(217,119,87,.25);border-radius:20px;padding:5px 12px 5px 8px;font-size:.74rem}}
    .user-av{{width:24px;height:24px;border-radius:50%;background:linear-gradient(135deg,#D97757,#C06845);display:flex;align-items:center;justify-content:center;font-size:.68rem;font-weight:800;color:#fff;flex-shrink:0}}
    .user-nm{{color:#C06845;font-weight:600}}.user-cl{{color:#a8a7a3;font-size:.68rem}}
    .logout-btn{{background:none;border:1px solid rgba(255,255,255,.15);color:#787772;border-radius:6px;font-size:.72rem;padding:4px 9px;cursor:pointer;font-family:inherit;margin-left:4px;transition:all .2s}}
    .logout-btn:hover{{background:rgba(192,57,43,.1);color:#C0392B;border-color:rgba(192,57,43,.3)}}
    </style>
    <div class="user-pill">
      <div class="user-av">{user['name'][0].upper()}</div>
      <div><div class="user-nm">{user['name']}</div><div class="user-cl">{user['class']}</div></div>
    </div>
    <a href="/logout" style="text-decoration:none"><button class="logout-btn">&#9203; Logout</button></a>"""
    html = html.replace(
        '</div>\n</div>\n\n<div id="layout">',
        user_html + '\n  </div>\n</div>\n\n<div id="layout">'
    )
    return html, 200, {'Content-Type':'text/html; charset=utf-8'}

def get_client():
    if not API_KEY: raise ValueError("ANTHROPIC_API_KEY not set!")
    return _ant.Anthropic(api_key=API_KEY)

SYS = ("You are AXIOM - Adaptive eXpert Intelligence for Optimized Mentoring. "
       "Elite AI teaching agent for IILM University Gurugram. Developed by Dr. Amar Shukla. "
       "Specialize in DSA and Deep Learning. Use markdown, headings, python code blocks. Be precise.")

def detect_intent(text):
    t = text.lower()
    if re.search(r'session\s*\d+|give.*content|full.*content', t):
        m = re.search(r'session\s*(\d+)', t)
        return 'session', {'num': m.group(1) if m else '1'}
    if re.search(r'mcq|quiz|multiple choice', t): return 'mcq', {}
    if re.search(r'study plan|schedule|prepare', t): return 'plan', {}
    if re.search(r'interview|placement', t): return 'interview', {}
    if re.search(r'explain|how does|what is|what are', t): return 'explain', {}
    return 'general', {}

PREFIXES = {
    'session':   "Generate complete structured teaching content.\n## Learning Objectives\n## Key Concepts\n## Python Implementation\n## Practice Problems\n## Quick Summary\n\nUser request: ",
    'mcq':       "Generate MCQ questions. Each: 4 options A/B/C/D, mark CORRECT.\n\nUser request: ",
    'plan':      "Create study plan as markdown table: Week|Days|Topics|Tasks|Milestone.\n\nUser request: ",
    'interview': "Generate interview Q&A.\n### Q[n]: [question]\n**Answer:** [detailed]\n\nUser request: ",
    'explain':   "Explain using: analogy, steps, diagram, Python code, complexity.\n\nUser request: ",
}
TOOL_NAMES = {'session':'get_session_content','mcq':'generate_mcq','plan':'generate_study_plan',
              'interview':'interview_prep','explain':'explain_concept','general':None}

def run_agent(messages):
    cli   = get_client()
    built = [{'role':m['role'],'content':PREFIXES.get(detect_intent(m['content'])[0],'')+m['content']}
             if m['role']=='user' else m for m in messages]
    resp  = cli.messages.create(model='claude-opus-4-5',max_tokens=2048,system=SYS,messages=built)
    intent,_ = detect_intent(messages[-1].get('content',''))
    return resp.content[0].text, TOOL_NAMES.get(intent)

def compute_analytics(scores):
    if not scores: return {}
    pcts = [s.get('pct',0) for s in scores]; avg = sum(pcts)/len(pcts)
    return {'avg':round(avg,1),'trend':'improving' if len(pcts)>1 and pcts[-1]>=pcts[0] else 'declining',
            'at_risk':avg<50,'total':len(pcts),'best':max(pcts),'worst':min(pcts)}

@app.route('/chat', methods=['POST'])
def chat_api():
    if not check_auth(): return jsonify({'error':'Not logged in'}),401
    try:
        msgs = request.get_json(force=True).get('messages',[])
        if not msgs: return jsonify({'error':'No messages'}),400
        reply,tool = run_agent(msgs)
        return jsonify({'reply':reply,'tool_used':tool})
    except _ant.AuthenticationError: return jsonify({'error':'Bad API Key'}),401
    except _ant.RateLimitError:      return jsonify({'error':'Rate limit — wait 30s'}),429
    except Exception as e:           return jsonify({'error':str(e)}),500

@app.route('/academic/question-bank', methods=['POST'])
def question_bank():
    if not check_auth(): return jsonify({'error':'Not logged in'}),401
    try:
        cli = get_client(); data = request.get_json(force=True)
        topic,count,types = data.get('topic','Arrays'),data.get('count',10),data.get('types',['mcq','short','code'])
        p = f"Generate question bank on '{topic}' with {count} questions. Types: {', '.join(types)}.\n**MCQ:** A/B/C/D\n**Short Answer:** 2-3 sentences\n**Coding:** problem + output"
        resp = cli.messages.create(model='claude-opus-4-5',max_tokens=2048,system=SYS,messages=[{'role':'user','content':p}])
        return jsonify({'bank':resp.content[0].text})
    except Exception as e: return jsonify({'error':str(e)}),500

@app.route('/academic/evaluate', methods=['POST'])
def evaluate_answer():
    if not check_auth(): return jsonify({'error':'Not logged in'}),401
    try:
        cli = get_client(); data = request.get_json(force=True)
        q,a,m = data.get('question',''),data.get('answer',''),data.get('marks',10)
        p = f"Evaluate answer.\nQ: {q}\nA: {a}\nMarks: {m}\n**Score:** [X/{m}]\n**Feedback:**\n**Missing:**\n**Model Answer:**"
        resp = cli.messages.create(model='claude-opus-4-5',max_tokens=1024,system=SYS,messages=[{'role':'user','content':p}])
        return jsonify({'evaluation':resp.content[0].text})
    except Exception as e: return jsonify({'error':str(e)}),500

@app.route('/academic/analytics', methods=['POST'])
def academic_analytics():
    if not check_auth(): return jsonify({'error':'Not logged in'}),401
    try:
        cli = get_client(); data = request.get_json(force=True)
        scores,prog = data.get('scores',[]),data.get('progress',{})
        stats = compute_analytics(scores)
        p = (f"Analyze performance:\nScores: {[s.get('pct') for s in scores]}\n"
             f"Topics: {[s.get('topic') for s in scores]}\nDSA: {len(prog.get('dsa',[]))}/20\n"
             f"DL: {len(prog.get('dl',[]))}/20\nAvg: {stats.get('avg','N/A')}%\n\n"
             "## Summary\n## Weak Areas\n## Strong Areas\n## At-Risk\n## Action Plan")
        resp = cli.messages.create(model='claude-opus-4-5',max_tokens=1024,system=SYS,messages=[{'role':'user','content':p}])
        return jsonify({'analysis':resp.content[0].text,'stats':stats})
    except Exception as e: return jsonify({'error':str(e)}),500

@app.route('/run-code', methods=['POST'])
def run_code():
    if not check_auth(): return jsonify({'error':'Not logged in'}),401
    try:
        code = request.get_json(force=True).get('code','')
        if not code.strip(): return jsonify({'error':'No code'}),400
        with tempfile.NamedTemporaryFile(mode='w',suffix='.py',delete=False) as f:
            f.write(code); tmp=f.name
        start=time.time()
        try:
            r=subprocess.run(['python3',tmp],capture_output=True,text=True,timeout=10)
            return jsonify({'output':r.stdout or '(No output)','time':time.time()-start}) if r.returncode==0 else jsonify({'error':r.stderr})
        except subprocess.TimeoutExpired: return jsonify({'error':'Timed out (10s)'})
        finally: os.unlink(tmp)
    except Exception as e: return jsonify({'error':str(e)}),500

@app.route('/extract-pdf', methods=['POST'])
def extract_pdf():
    if not check_auth(): return jsonify({'error':'Not logged in'}),401
    try:
        import PyPDF2,io
        d=request.get_json(force=True).get('data','')
        reader=PyPDF2.PdfReader(io.BytesIO(base64.b64decode(d)))
        return jsonify({'text':''.join(p.extract_text() or '' for p in reader.pages)[:8000]})
    except Exception as e: return jsonify({'error':str(e)}),500

@app.route('/health')
def health():
    return jsonify({'status':'ok','app':'AXIOM','version':'2.1'})

if __name__ == '__main__':
    print("="*50)
    print("  AXIOM v2.1 — Dr. Amar Shukla — IILM University")
    print(f"  URL: http://0.0.0.0:{PORT}")
    print("="*50)
    app.run(host='0.0.0.0', port=PORT, debug=False, use_reloader=False)

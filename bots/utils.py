import os, requests, smtplib, json
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication

def load_cv():
    try:
        with open('data/cv.txt', 'r') as f:
            return f.read()
    except:
        return "Jonathan Ayodeji Simon, Full-Stack Web Developer, React, Next.js, Node.js, JavaScript, TypeScript, Tailwind, Firebase, Projects: NaijaStack (naijastack.netlify.app) and Koxios, GitHub: github.com/Joezy-24, Email: joezydev@gmail.com"

def is_worldwide(loc):
    loc = (loc or '').lower()
    if not loc:
        return True
    if any(x in loc for x in ['us only', 'eu only', 'uk only', 'canada only', 'australia only', 'asia only', 'europe only']):
        return False
    if any(x in loc for x in ['worldwide', 'remote', 'anywhere', 'global']):
        return True
    return False

def is_junior(text):
    text = text.lower()
    if any(x in text for x in ['senior', 'lead', 'principal', 'staff', 'manager', 'director', 'cto']):
        return False
    return True

def send_gmail(subject, body, attach_cv=False):
    user = os.environ.get('GMAIL_USER')
    pw = os.environ.get('GMAIL_APP_PASSWORD')
    if not user or not pw: return
    msg = MIMEMultipart()
    msg['Subject'] = subject
    msg['From'] = user
    msg['To'] = user
    msg.attach(MIMEText(body))
    if attach_cv:
        try:
            with open('data/cv.txt', 'rb') as f:
                part = MIMEApplication(f.read(), Name='Jonathan_Simon_CV.txt')
                part['Content-Disposition'] = 'attachment; filename="Jonathan_Simon_CV.txt"'
                msg.attach(part)
        except:
            pass
    try:
        server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
        server.login(user, pw)
        server.send_message(msg)
        server.quit()
    except Exception as e:
        print(f"Email error: {e}")

def gemini_letter(job_title, company, desc):
    key = os.environ.get('GEMINI_API_KEY', '')
    cv = load_cv()
    prompt = f"You are Jonathan Ayodeji Simon. Use this FULL CV:\n{cv}\n\nWrite a 120-word cover letter for Title={job_title}, Company={company}, Description={desc[:800]}. Match job type and requirements using only skills and projects from CV. Do not invent experience. If job is Frontend, focus on React, Next.js, Tailwind, NaijaStack. If Backend, focus on Node, Firebase, APIs, Koxios. If Full-Stack, focus on both. Human tone, no AI words like delve or tapestry. End with portfolio naijastack.netlify.app and GitHub github.com/Joezy-24 and ready to start."
    for model in ['gemini-3.8-flash', 'gemini-3.5-flash-lite']:
        try:
            r = requests.post(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}', json={'contents': [{'parts': [{'text': prompt}]}]}, timeout=30)
            return r.json()['candidates'][0]['content']['parts'][0]['text']
        except:
            continue
    return f"Hi, I am Jonathan Ayodeji Simon, Full-Stack Developer. I fit {job_title} at {company} with React, Next.js, Node. Portfolio: naijastack.netlify.app, GitHub: github.com/Joezy-24. Ready to start."

def gemini_email(job_title, company, desc):
    key = os.environ.get('GEMINI_API_KEY', '')
    cv = load_cv()
    prompt = f"You are Jonathan Ayodeji Simon. Use this FULL CV:\n{cv}\n\nWrite a job application email for Title={job_title}, Company={company}, Description={desc[:800]}. Subject line: Application for {job_title} - Jonathan Ayodeji Simon. Body 150 words, match job type and requirements, only use skills from CV, no lies. Human tone. Include portfolio and GitHub. End with available for remote freelance, flexible hours."
    for model in ['gemini-3.8-flash', 'gemini-3.5-flash-lite']:
        try:
            r = requests.post(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}', json={'contents': [{'parts': [{'text': prompt}]}]}, timeout=30)
            return r.json()['candidates'][0]['content']['parts'][0]['text']
        except:
            continue
    return f"Hi, I am Jonathan Ayodeji Simon, Full-Stack Developer applying for {job_title} at {company}. Portfolio: naijastack.netlify.app, GitHub: github.com/Joezy-24. Ready to start."

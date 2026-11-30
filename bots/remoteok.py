import requests, json, os, re, sys, smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
sys.path.append('.')
try:
    from bots.utils import is_worldwide, is_junior, gemini_email, load_cv, send_gmail
except:
    from utils import is_worldwide, is_junior, gemini_email, load_cv, send_gmail

def load_seen():
    try:
        with open('data/seen_jobs.json', 'r') as f:
            return json.load(f)
    except:
        return []

def save_seen(seen):
    try:
        os.makedirs('data', exist_ok=True)
        with open('data/seen_jobs.json', 'w') as f:
            json.dump(seen[-500:], f)
    except:
        pass

def extract_email(desc):
    # Regex to find standard emails in the job description
    match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', desc)
    return match.group(0) if match else None

def send_application_email(to_email, subject, body, cv_text):
    user = os.environ.get('GMAIL_USER')
    pw = os.environ.get('GMAIL_APP_PASSWORD')
    if not user or not pw:
        print("Missing Gmail credentials")
        return False
        
    msg = MIMEMultipart()
    msg['Subject'] = subject
    msg['From'] = user
    msg['To'] = to_email
    msg.attach(MIMEText(body))
    
    # Attach CV
    part = MIMEApplication(cv_text.encode('utf-8'), Name='Jonathan_Simon_CV.txt')
    part['Content-Disposition'] = 'attachment; filename="Jonathan_Simon_CV.txt"'
    msg.attach(part)
    
    try:
        server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
        server.login(user, pw)
        server.send_message(msg)
        server.quit()
        return True
    except Exception as e:
        print(f"Failed to send email to {to_email}: {e}")
        return False

def main():
    seen = load_seen()
    seen_links = set(seen)
    jobs = []
    cv_text = load_cv()
    
    try:
        r = requests.get('https://remoteok.com/api', headers={'User-Agent': 'JobAgent'}, timeout=20)
        data = r.json()[1:101]
        for j in data:
            title = j.get('position', '')
            company = j.get('company', '')
            link = j.get('url', '')
            loc = j.get('location', '')
            tags = ' '.join(j.get('tags', []))
            text = (title + ' ' + tags).lower()
            
            if link in seen_links: continue
            if not is_worldwide(loc): continue
            if not is_junior(text): continue
            if not any(k in text for k in ['web', 'react', 'next', 'node', 'javascript', 'frontend', 'full stack', 'full-stack', 'backend']):
                continue
                
            desc = re.sub('<[^>]+>', '', j.get('description', '') or '')[:800]
            jobs.append({'title': title, 'company': company, 'link': link, 'loc': loc or 'Worldwide', 'desc': desc})
            if len(jobs) >= 3: break
    except Exception as e:
        print(f"Fetch error: {e}")
        return

    if not jobs:
        print("No new matching jobs")
        return

    applied_count = 0
    drafted_count = 0
    new_links = []
    
    for job in jobs:
        # 1. Generate the tailored email
        email_body = gemini_email(job['title'], job['company'], job['desc'])
        subject = f"Application for {job['title']} - Jonathan Ayodeji Simon"
        
        # 2. Try to find an email address to send directly
        target_email = extract_email(job['desc'])
        
        if target_email:
            # Apply automatically via Email
            success = send_application_email(target_email, subject, email_body, cv_text)
            if success:
                applied_count += 1
                print(f"✅ Auto-applied via email to {target_email} for {job['title']}")
            else:
                drafted_count += 1
        else:
            # No email found, send to yourself as a draft
            send_gmail(f"DRAFT: {subject}", f"Could not find email. Apply here: {job['link']}\n\n{email_body}", attach_cv=True)
            drafted_count += 1
            
        new_links.append(job['link'])

    # Send a summary to yourself
    summary = f"RemoteOK Run Finished:\n✅ Auto-Applied: {applied_count}\n📝 Drafts Sent (No email found): {drafted_count}"
    send_gmail('Job Agent - RemoteOK Summary', summary, attach_cv=False)
    
    save_seen(seen + new_links)
    print(f"Run complete. Applied: {applied_count}, Drafted: {drafted_count}")

if __name__ == '__main__':
    main()

import requests, json, os, re, sys, xml.etree.ElementTree as ET, smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
sys.path.append('.')
try:
    from bots.utils import is_worldwide, is_junior, gemini_letter, send_gmail, load_cv
    from bots.form_filler import fill_form
except:
    from utils import is_worldwide, is_junior, gemini_letter, send_gmail, load_cv
    from form_filler import fill_form

STATS_FILE = 'data/daily_stats.json'

def load_seen():
    try:
        with open('data/seen_jobs.json', 'r') as f:
            return json.load(f)
    except:
        return []

def save_seen(seen):
    os.makedirs('data', exist_ok=True)
    with open('data/seen_jobs.json', 'w') as f:
        json.dump(seen[-1000:], f)

def record_stat(platform, status):
    try:
        with open(STATS_FILE, 'r') as f:
            stats = json.load(f)
    except:
        stats = {}
    
    if platform not in stats:
        stats[platform] = {'applied': 0, 'drafted': 0}
    
    if status == 'applied':
        stats[platform]['applied'] += 1
    elif status == 'drafted':
        stats[platform]['drafted'] += 1
        
    with open(STATS_FILE, 'w') as f:
        json.dump(stats, f)

def extract_email(desc):
    match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', desc)
    return match.group(0) if match else None

def send_application_email(to_email, subject, body, cv_text):
    user = os.environ.get('GMAIL_USER')
    pw = os.environ.get('GMAIL_APP_PASSWORD')
    if not user or not pw: return False
        
    msg = MIMEMultipart()
    msg['Subject'] = subject
    msg['From'] = user
    msg['To'] = to_email
    msg.attach(MIMEText(body))
    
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

    # 1. RemoteOK
    try:
        r = requests.get('https://remoteok.com/api', headers={'User-Agent': 'JobAgent'}, timeout=20)
        for j in r.json()[1:50]:
            jobs.append({'platform': 'RemoteOK', 'title': j.get('position', ''), 'company': j.get('company', ''), 'link': j.get('url', ''), 'loc': j.get('location', ''), 'desc': re.sub('<[^>]+>', '', j.get('description', '') or '')[:800]})
    except Exception as e: print(f"RemoteOK error: {e}")

    # 2. Remotive
    try:
        r = requests.get('https://remotive.com/api/remote-jobs?limit=50', timeout=20)
        for j in r.json().get('jobs', []):
            jobs.append({'platform': 'Remotive', 'title': j.get('title', ''), 'company': j.get('company_name', ''), 'link': j.get('url', ''), 'loc': j.get('candidate_required_location', ''), 'desc': re.sub('<[^>]+>', '', j.get('description', '') or '')[:800]})
    except Exception as e: print(f"Remotive error: {e}")

    # 3. Jobicy
    try:
        r = requests.get('https://jobicy.com/api/v2/remote-jobs?count=50', timeout=20)
        for j in r.json().get('jobs', []):
            jobs.append({'platform': 'Jobicy', 'title': j.get('jobTitle', ''), 'company': j.get('companyName', ''), 'link': j.get('url', ''), 'loc': j.get('jobGeo', ''), 'desc': re.sub('<[^>]+>', '', j.get('jobDescription', '') or '')[:800]})
    except Exception as e: print(f"Jobicy error: {e}")

    # 4. Himalayas (RSS)
    try:
        r = requests.get('https://himalayas.app/jobs/rss', timeout=20)
        root = ET.fromstring(r.content)
        for item in root.findall('.//item')[:30]:
            jobs.append({'platform': 'Himalayas', 'title': item.findtext('title', ''), 'company': 'Himalayas', 'link': item.findtext('link', ''), 'loc': 'Worldwide', 'desc': re.sub('<[^>]+>', '', item.findtext('description', '') or '')[:800]})
    except Exception as e: print(f"Himalayas error: {e}")

    # 5. Arbeitnow
    try:
        r = requests.get('https://www.arbeitnow.com/api/job-board-api', timeout=20)
        for j in r.json().get('data', [])[:50]:
            jobs.append({'platform': 'Arbeitnow', 'title': j.get('title', ''), 'company': j.get('company_name', ''), 'link': j.get('url', ''), 'loc': 'Remote' if j.get('remote') else j.get('location', ''), 'desc': re.sub('<[^>]+>', '', j.get('description', '') or '')[:800]})
    except Exception as e: print(f"Arbeitnow error: {e}")

    new_links = []

    for job in jobs:
        title = job['title']
        link = job['link']
        desc = job['desc']
        loc = job['loc']
        company = job['company']
        platform = job['platform']

        if not link or link in seen_links: continue
        if not is_worldwide(loc) or not is_junior(title): continue
        
        text = (title + ' ' + desc).lower()
        if not any(k in text for k in ['web', 'react', 'next', 'node', 'javascript', 'frontend', 'full stack', 'full-stack', 'backend', 'developer', 'engineer']):
            continue

        print(f"Processing: {title} at {company} ({platform})")
        email_body = gemini_letter(title, company, desc)
        subject = f"Application for {title} - Jonathan Ayodeji Simon"
        target_email = extract_email(desc)
        
        if target_email:
            success = send_application_email(target_email, subject, email_body, cv_text)
            if success:
                record_stat(platform, 'applied')
                print(f"✅ Auto-applied via email")
            else:
                record_stat(platform, 'drafted')
                send_gmail(f"DRAFT: {subject}", f"Email failed. Apply here: {link}\n\n{email_body}", attach_cv=True)
        else:
            print("No email found. Attempting web form...")
            success = fill_form(link, title, email_body)
            if success:
                record_stat(platform, 'applied')
                print(f"✅ Auto-applied via Web Form")
            else:
                record_stat(platform, 'drafted')
                send_gmail(f"DRAFT: {subject}", f"Form automation failed. Apply manually: {link}\n\n{email_body}", attach_cv=True)
            
        new_links.append(link)

    save_seen(seen + new_links)
    print(f"Scraper Run Complete.")

if __name__ == '__main__':
    main()

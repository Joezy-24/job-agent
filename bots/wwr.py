import requests, json, os, re, sys, xml.etree.ElementTree as ET
sys.path.append('.')
try:
    from bots.utils import is_worldwide, is_junior, gemini_letter, send_gmail
except:
    from utils import is_worldwide, is_junior, gemini_letter, send_gmail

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

def main():
    seen = load_seen()
    seen_links = set(seen)
    jobs = []
    try:
        r = requests.get('https://weworkremotely.com/categories/remote-programming-jobs.rss', headers={'User-Agent': 'JobAgent'}, timeout=20)
        root = ET.fromstring(r.content)
        for item in root.findall('.//item')[:50]:
            title_full = item.findtext('title', '')
            link = item.findtext('link', '')
            desc_raw = item.findtext('description', '')
            desc = re.sub('<[^>]+>', '', desc_raw or '')[:800]
            if link in seen_links:
                continue
            text = title_full.lower()
            if not is_junior(text):
                continue
            if 'us only' in desc.lower() or 'eu only' in desc.lower():
                continue
            if not any(k in text for k in ['web', 'react', 'next', 'node', 'javascript', 'frontend', 'full stack', 'full-stack', 'backend', 'developer', 'engineer']):
                continue
            if ' - ' in title_full:
                parts = title_full.split(' - ', 1)
                company = parts[0].strip()
                title = parts[1].strip()
            else:
                company = 'We Work Remotely'
                title = title_full
            if ':' in title:
                title = title.split(':', 1)[-1].strip()
            jobs.append({'title': title, 'company': company, 'link': link, 'loc': 'Worldwide Remote', 'desc': desc})
            if len(jobs) >= 3:
                break
    except Exception as e:
        print(f"Fetch error: {e}")
        return

    if not jobs:
        print("No new matching WWR jobs")
        return

    body_parts = ['WORLDWIDE REMOTE FREELANCE - NIGERIA CAN APPLY - WE WORK REMOTELY:\n']
    new_links = []
    for job in jobs:
        letter = gemini_letter(job['title'], job['company'], job['desc'])
        body_parts.append(f"\n--- {job['title']} at {job['company']} | {job['loc']} | {job['link']} ---\n{letter}\n")
        new_links.append(job['link'])

    body = '\n'.join(body_parts)
    body += '\n\nAgent rule: Worldwide, remote, freelance, Nigeria can apply. No Senior, no US only. Cover letter tailored from full CV.'
    send_gmail('Job Agent - We Work Remotely Worldwide', body, attach_cv=False)
    save_seen(seen + new_links)
    print(f"Sent {len(jobs)} WWR jobs")

if __name__ == '__main__':
    main()

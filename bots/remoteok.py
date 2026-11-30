import requests, json, os, re, sys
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
        r = requests.get('https://remoteok.com/api', headers={'User-Agent': 'JobAgent'}, timeout=20)
        data = r.json()[1:101]
        for j in data:
            title = j.get('position', '')
            company = j.get('company', '')
            link = j.get('url', '')
            loc = j.get('location', '')
            tags = ' '.join(j.get('tags', []))
            text = (title + ' ' + tags).lower()
            if link in seen_links:
                continue
            if not is_worldwide(loc):
                continue
            if not is_junior(text):
                continue
            if not any(k in text for k in ['web', 'react', 'next', 'node', 'javascript', 'frontend', 'full stack', 'full-stack', 'backend']):
                continue
            desc = re.sub('<[^>]+>', '', j.get('description', '') or '')[:800]
            jobs.append({'title': title, 'company': company, 'link': link, 'loc': loc or 'Worldwide', 'desc': desc})
            if len(jobs) >= 3:
                break
    except Exception as e:
        print(f"Fetch error: {e}")
        return

    if not jobs:
        print("No new matching jobs")
        return

    body_parts = ['WORLDWIDE REMOTE FREELANCE - NIGERIA CAN APPLY - REMOTEOK:\n']
    new_links = []
    for job in jobs:
        letter = gemini_letter(job['title'], job['company'], job['desc'])
        body_parts.append(f"\n--- {job['title']} at {job['company']} | {job['loc']} | {job['link']} ---\n{letter}\n")
        new_links.append(job['link'])

    body = '\n'.join(body_parts)
    body += '\n\nAgent rule: Worldwide, remote, freelance, Nigeria can apply. No Senior, no US only. Cover letter tailored from full CV.'
    send_gmail('Job Agent - RemoteOK Worldwide', body, attach_cv=False)
    save_seen(seen + new_links)
    print(f"Sent {len(jobs)} jobs")

if __name__ == '__main__':
    main()

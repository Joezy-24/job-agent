import os, sys, time, random, json, re, requests
sys.path.append('.')
try:
    from bots.utils import is_worldwide, is_junior, gemini_letter, send_gmail, load_cv
except:
    from utils import is_worldwide, is_junior, gemini_letter, send_gmail, load_cv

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

def job_states_price(desc):
    # Check if job already wrote $ amount or budget
    if re.search(r'\$\s*\d+', desc or ''):
        return True
    if any(w in (desc or '').lower() for w in ['budget', 'pay is', 'salary', 'rate is', 'compensation']):
        return True
    return False

def get_price_for_job(title, desc):
    text = (title + ' ' + desc).lower()
    if 'landing' in text:
        return "$200 for landing page"
    if 'business website' in text or 'company website' in text or 'business site' in text:
        return "$450 for business website"
    if 'e-commerce' in text or 'ecommerce' in text or 'shop' in text:
        return "$800 for e-commerce website"
    if 'web app' in text or 'custom app' in text or 'full-stack' in text or 'full stack' in text:
        return "From $1,200 for custom web app"
    if 'frontend' in text or 'front-end' in text:
        return "$300 for frontend work"
    if 'backend' in text or 'back-end' in text or 'api' in text:
        return "$500 for backend work"
    return "$200 for landing page, $450 for business website, from $1,200 for custom web app"

def get_price_paragraph(title, desc):
    if job_states_price(desc):
        m = re.findall(r'\$\s*\d+', desc or '')
        budget = m[0] if m else "your budget"
        return f"I can work within {budget} as stated in your job. I am flexible and will deliver within your budget."
    else:
        price = get_price_for_job(title, desc)
        return f"My price for this type of work is {price}. This is based on scope, I am flexible and will give exact quote after we discuss scope."

def main():
    email = os.environ.get('WELLFOUND_EMAIL', '')
    password = os.environ.get('WELLFOUND_PASSWORD', '')
    if not email or not password:
        send_gmail('Wellfound - Login Missing', 'WELLFOUND_EMAIL or PASSWORD missing in Secrets.', attach_cv=False)
        return
    try:
        from playwright.sync_api import sync_playwright
    except:
        send_gmail('Wellfound - Playwright Missing', 'Playwright not installed. Use manual link: https://wellfound.com/jobs?remote=true&job_types=freelance', attach_cv=False)
        return
    seen = load_seen()
    seen_links = set(seen)
    applied = []
    skipped = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(user_agent='Mozilla/5.0')
        page.goto('https://wellfound.com/login', timeout=30000)
        page.wait_for_timeout(random.randint(5000, 8000))
        content = page.content().lower()
        if 'captcha' in content or 'verify you are human' in content:
            send_gmail('Wellfound - Need Manual Login', 'Wellfound showed captcha. Please login manually once, bot stopped safely, no bypass.', attach_cv=False)
            browser.close()
            return
        try:
            page.fill('input[type="email"]', email)
            time.sleep(random.randint(2, 4))
            page.fill('input[type="password"]', password)
            time.sleep(random.randint(2, 4))
            page.click('button[type="submit"]')
            page.wait_for_timeout(random.randint(8000, 12000))
        except Exception as e:
            print(f"Login error: {e}")
        content2 = page.content().lower()
        if 'two-factor' in content2 or 'verification code' in content2 or 'captcha' in content2:
            send_gmail('Wellfound - Need 2FA', 'Wellfound asked for 2FA or captcha. Please login manually, bot stopped safely.', attach_cv=False)
            browser.close()
            return
        page.goto('https://wellfound.com/jobs?remote=true&job_types=freelance&roles=Full-Stack+Engineer%2CFront-End+Engineer%2CBack-End+Engineer', timeout=30000)
        page.wait_for_timeout(random.randint(8000, 12000))
        links = []
        try:
            anchors = page.query_selector_all('a[href*="/jobs/"]')
            for a in anchors[:20]:
                href = a.get_attribute('href')
                if href and '/jobs/' in href and href not in links:
                    if not href.startswith('http'):
                        href = 'https://wellfound.com' + href
                    if href not in seen_links:
                        links.append(href)
        except Exception as e:
            print(f"Link error: {e}")
        count = 0
        for link in links:
            if count >= 3:
                break
            try:
                page.goto(link, timeout=30000)
                page.wait_for_timeout(random.randint(8000, 12000))
                title = page.title()
                page_text = page.content()
                text_lower = page_text.lower()
                if 'senior' in text_lower[:2000] or 'us only' in text_lower[:2000]:
                    skipped.append(link)
                    continue
                # Fully autonomous price logic
                desc_text = re.sub('<[^>]+>', '', page_text)[:1000]
                price_para = get_price_paragraph(title, desc_text)
                letter = gemini_letter(title, 'Wellfound Startup', desc_text)
                full_letter = letter + f"\n\nPricing: {price_para}"
                # Try Apply
                apply_btn = page.query_selector('button:has-text("Apply")')
                if not apply_btn:
                    skipped.append(link + ' - no Easy Apply, manual')
                    continue
                apply_btn.click()
                page.wait_for_timeout(random.randint(5000, 8000))
                # Fill cover letter
                try:
                    textarea = page.query_selector('textarea')
                    if textarea:
                        textarea.fill(full_letter)
                        time.sleep(random.randint(2, 4))
                except:
                    pass
                # Fill rate / price field if exists - fully autonomous
                try:
                    rate_inputs = page.query_selector_all('input[placeholder*="rate"], input[placeholder*="price"], input[placeholder*="salary"], input[name*="rate"]')
                    for inp in rate_inputs:
                        inp.fill(get_price_for_job(title, desc_text))
                        time.sleep(1)
                except:
                    pass
                submit = page.query_selector('button[type="submit"]')
                if submit:
                    submit.click()
                    page.wait_for_timeout(random.randint(5000, 8000))
                    applied.append(link + f" | Price: {price_para}")
                    count += 1
                    time.sleep(random.randint(10, 15))
                else:
                    skipped.append(link + ' - no submit, manual')
            except Exception as e:
                print(f"Apply error {link}: {e}")
                skipped.append(link)
                continue
        browser.close()
    body = f"WELLFOUND AUTO-APPLY DONE - FULLY AUTONOMOUS:\n\nApplied to {len(applied)} jobs:\n" + "\n".join(applied) + f"\n\nSkipped {len(skipped)} jobs:\n" + "\n".join(skipped) + "\n\nPrice rule: If job states price, bot matched job budget. If job did not state price, bot added price based on job type: Landing $200, Business $450, Custom App from $1,200, E-commerce $800. Fully autonomous, no pause for rate."
    send_gmail('Job Agent - Wellfound Auto-Apply Done', body, attach_cv=False)
    save_seen(seen + applied + [s.split(' - ')[0] for s in skipped if s.startswith('http')])
    print(f"Wellfound done: {len(applied)} applied")

if __name__ == '__main__':
    main()

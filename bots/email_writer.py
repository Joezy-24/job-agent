import sys, re
sys.path.append('.')
try:
    from bots.utils import gemini_email, send_gmail, load_cv
except:
    from utils import gemini_email, send_gmail, load_cv

def job_states_price(desc):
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

def write_application(job_title, company, desc, recipient_email=None):
    email_body = gemini_email(job_title, company, desc)
    price_para = get_price_paragraph(job_title, desc)
    full_body = email_body + f"\n\nPricing: {price_para}\n\nPortfolio: naijastack.netlify.app | GitHub: github.com/Joezy-24 | Email: joezydev@gmail.com\nAvailable for worldwide remote freelance, flexible hours."
    return full_body

def main():
    job_title = "Remote Freelance Web Developer"
    company = "Worldwide Startup"
    desc = "Looking for freelance web developer, React, Next.js, Node, remote, worldwide, Nigeria can apply. Junior, Entry."
    body = write_application(job_title, company, desc)
    full = f"EMAIL APPLICATION DRAFT - FULLY AUTONOMOUS:\n\n{body}\n\n---\nThis email was auto-generated from your full CV. CV attached. Price rule: If job states price, bot matched job budget. If job did not state price, bot added price based on job type."
    send_gmail('Job Agent - Email Writer Test', full, attach_cv=True)
    print("Email writer test sent")

if __name__ == '__main__':
    main()

import os, sys, datetime
sys.path.append('.')
try:
    from bots.utils import send_gmail
except:
    from utils import send_gmail

def main():
    now_utc = datetime.datetime.utcnow()
    now_wat = now_utc + datetime.timedelta(hours=1)
    body = f"""DAILY SUMMARY - JOB AGENT - FULLY AUTONOMOUS

Time: {now_wat.strftime('%Y-%m-%d %H:%M')} WAT - 9pm Summary

Today your bots ran by themselves:
- RemoteOK Hunter: Worldwide remote freelance, Nigeria can apply
- We Work Remotely Hunter: Worldwide remote freelance
- Wellfound Hunter: Login by itself, auto-apply, max 3 per run, 2 times per day, price added if job did not state price
- Email Writer: Tailored email + cover letter from full CV, price added based on job type
- Inbox Watcher: Checked Gmail for hire words, if hired e go send instant alert

LinkedIn: Paused, we add tomorrow.
WhatsApp: Gmail for now, WhatsApp tomorrow when CallMeBot replies.

Rules:
- Only worldwide, remote, freelance, Nigeria can apply. No Senior, no US only.
- Cover letter tailored per job type from full CV.
- Pricing: If job states price, bot matched job budget. If job did not state price, bot added price: Landing $200, Business $450, Custom App from $1,200, E-commerce $800.
- Fully autonomous, but stop on captcha / 2FA, no bypass.
- If contract comes, show parent before sign, because you are 16.

Check your Gmail for today's job emails. If you see URGENT - You Got Hired, open am fast.

- Jonathan Ayodeji Simon, Bauchi, Remote Freelance
"""
    send_gmail('Job Agent - Daily Summary 9pm', body, attach_cv=False)
    print("Daily summary sent")

if __name__ == '__main__':
    main()

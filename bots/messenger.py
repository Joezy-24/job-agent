import os, sys, datetime, json
sys.path.append('.')
try:
    from bots.utils import send_gmail
except:
    from utils import send_gmail

def main():
    stats_file = 'data/daily_stats.json'
    
    # 1. Load Stats
    stats = {}
    try:
        with open(stats_file, 'r') as f:
            stats = json.load(f)
    except:
        pass

    # 2. Calculate Totals
    total_applied = sum(p.get('applied', 0) for p in stats.values())
    total_drafted = sum(p.get('drafted', 0) for p in stats.values())
    
    now_utc = datetime.datetime.utcnow()
    now_wat = now_utc + datetime.timedelta(hours=1)

    # 3. Build Report
    report = f"""DAILY SUMMARY - JOB AGENT - FULLY AUTONOMOUS

Time: {now_wat.strftime('%Y-%m-%d')} (WAT)

=== 📊 OVERALL TOTALS ===
✅ TOTAL AUTO-APPLIED: {total_applied}
📝 TOTAL DRAFTS (Needs manual apply): {total_drafted}

=== 🤖 BREAKDOWN BY PLATFORM ===
"""
    if not stats:
        report += "No jobs were found or processed today.\n"
    else:
        for platform, data in stats.items():
            if data.get('applied', 0) > 0 or data.get('drafted', 0) > 0:
                report += f"- {platform.capitalize()}: {data.get('applied', 0)} applied, {data.get('drafted', 0)} drafts\n"

    report += """
=== 📌 RULES APPLIED ===
- Only worldwide, remote, freelance.
- Cover letters tailored by Gemini 3.8.
- Pricing added automatically (Landing $200, Business $450, App $1,200+).
- Stopped on CAPTCHAs / 2FA safely.

Check your Gmail if you see DRAFTS or URGENT - You Got Hired.

- Jonathan Ayodeji Simon, Bauchi
"""

    # 4. Send Email
    send_gmail('Job Agent - Real Daily Summary', report, attach_cv=False)
    print("Real daily summary sent")

    # 5. Reset Stats for Tomorrow
    try:
        with open(stats_file, 'w') as f:
            json.dump({}, f)
    except Exception as e:
        print(f"Could not reset stats: {e}")

if __name__ == '__main__':
    main()

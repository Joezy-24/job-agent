import os, sys, time
from playwright.sync_api import sync_playwright

def fill_form(url, job_title, cover_letter):
    cv_path = 'data/cv.txt'
    if not os.path.exists(cv_path):
        return False

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False) # xvfb hides this
        page = browser.new_page()
        try:
            page.goto(url, timeout=45000)
            page.wait_for_timeout(3000)

            # Click "Apply" if it's a job description page
            for btn_text in ["Apply for this job", "Apply Now", "Apply"]:
                btn = page.query_selector(f'button:has-text("{btn_text}"), a:has-text("{btn_text}")')
                if btn:
                    btn.click()
                    page.wait_for_timeout(3000)
                    break

            # Standard Fields (Greenhouse/Lever)
            name_input = page.query_selector('input[name="name"], input[id="name"], input[name="first_name"]')
            if name_input: name_input.fill("Jonathan Ayodeji Simon")
            
            email_input = page.query_selector('input[name="email"], input[id="email"], input[type="email"]')
            if email_input: email_input.fill("joezydev@gmail.com")
            
            phone_input = page.query_selector('input[name="phone"], input[id="phone"], input[type="tel"]')
            if phone_input: phone_input.fill("+2348000000000")

            # Cover Letter
            textareas = page.query_selector_all('textarea')
            for ta in textareas:
                ta_name = (ta.get_attribute('name') or ta.get_attribute('id') or '').lower()
                if 'cover' in ta_name or 'message' in ta_name:
                    ta.fill(cover_letter)
                    break

            # Resume Upload
            file_input = page.query_selector('input[type="file"]')
            if file_input:
                file_input.set_input_files(cv_path)
                page.wait_for_timeout(2000)

            # Submit Button (UNCOMMENT to actually submit)
            submit_btn = page.query_selector('button[type="submit"], input[type="submit"]')
            if submit_btn:
                # submit_btn.click()
                # page.wait_for_timeout(5000)
                pass
                
            browser.close()
            return True
        except Exception as e:
            print(f"Form fill failed: {e}")
            browser.close()
            return False

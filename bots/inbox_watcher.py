import imaplib, email, os, sys
sys.path.append('.')
try:
    from bots.utils import send_gmail
except:
    from utils import send_gmail

def main():
    user = os.environ.get('GMAIL_USER', '')
    pw = os.environ.get('GMAIL_APP_PASSWORD', '')
    if not user or not pw:
        print("Missing Gmail secrets")
        return
    keywords = ['hired', 'offer', 'congratulations', 'welcome aboard', 'you are selected', 'job offer', 'we would like to hire', 'contract']
    found = []
    
    try:
        mail = imaplib.IMAP4_SSL('imap.gmail.com')
        mail.login(user, pw)
        mail.select('inbox')
        
        # Get unseen emails
        status, data = mail.search(None, 'UNSEEN')
        nums = data[0].split()[-20:] if data[0] else []
        
        for num in nums:
            _, msg_data = mail.fetch(num, '(RFC822)')
            msg = email.message_from_bytes(msg_data[0][1])
            subject = msg.get('Subject', '')
            sender = msg.get('From', '')
            body = ''
            
            if msg.is_multipart():
                for part in msg.walk():
                    if part.get_content_type() == 'text/plain':
                        try:
                            body = part.get_payload(decode=True).decode(errors='ignore')[:1000]
                        except:
                            body = ''
                        break
            else:
                try:
                    body = msg.get_payload(decode=True).decode(errors='ignore')[:1000] if msg.get_payload(decode=True) else ''
                except:
                    body = ''
                    
            text = (subject + ' ' + body).lower()
            if any(k in text for k in keywords):
                found.append(f"From: {sender} | Subject: {subject} | Preview: {body[:200]}")
                
            # Mark email as Seen so it doesn't alert again
            mail.store(num, '+FLAGS', '\\Seen')
            
        mail.close()
        mail.logout()
    except Exception as e:
        print(f"Inbox error: {e}")
        return
        
    if found:
        body = "HIRED ALERT - CHECK YOUR INBOX NOW:\n\n" + "\n".join(found) + "\n\nWhat to do:\n1. Open Gmail and read full email\n2. If na contract, show parent before you sign, because you are 16\n3. Reply fast, within 1 hour if possible"
        send_gmail('URGENT - You Got Hired?', body, attach_cv=False)
        print(f"Found {len(found)} hire emails")
    else:
        print("No hire email yet - Inbox Watcher active")

if __name__ == '__main__':
    main()

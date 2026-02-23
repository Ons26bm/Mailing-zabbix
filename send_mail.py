import pythoncom
import win32com.client
import sys

if len(sys.argv) <5 :
    print("Usage: python send_mail.py <to_email> <subject> <body> ")
    sys.exit(1)

pythoncom.CoInitialize()

to_email = sys.argv[1].strip()
subject = sys.argv[2].strip()
body = sys.argv[3].strip()
error = sys.argv[4].strip()



outlook = win32com.client.Dispatch('Outlook.Application')
mail = outlook.CreateItem(0)

mail.To = to_email
mail.Subject = subject
mail.Body = body + "\n\nErreur:\n" + error

mail.Send()
print(f"DEBUG: TO={repr(to_email)} SUBJECT={repr(subject)} BODY={repr(body)} ")

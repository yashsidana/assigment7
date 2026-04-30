import streamlit as st
import subprocess
import os
import zipfile
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email.mime.text import MIMEText
from email import encoders

# Use the program file name from Program 1
PROGRAM_FILE = "1015579.py"

def send_email(to_email, zip_filepath):
    # Try retrieving email credentials from environment variables
    # If using Gmail, you need an "App Password" rather than your real password.
    from_email = os.environ.get("SENDER_EMAIL")
    password = os.environ.get("SENDER_PASSWORD")
    
    if not from_email or not password:
        st.error("Error: Sender Email credentials are not set in environment variables (SENDER_EMAIL, SENDER_PASSWORD). You can temporarily hardcode them in the script for testing.")
        return False

    msg = MIMEMultipart()
    msg['From'] = from_email
    msg['To'] = to_email
    msg['Subject'] = "Your Mashup Audio File"

    body = "Please find attached your requested mashup audio file."
    msg.attach(MIMEText(body, 'plain'))

    try:
        with open(zip_filepath, "rb") as attachment:
            p = MIMEBase('application', 'octet-stream')
            p.set_payload(attachment.read())
            encoders.encode_base64(p)
            p.add_header('Content-Disposition', f"attachment; filename= {os.path.basename(zip_filepath)}")
            msg.attach(p)
    except Exception as e:
        st.error(f"Error reading zip file: {e}")
        return False

    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(from_email, password)
        text = msg.as_string()
        server.sendmail(from_email, to_email, text)
        server.quit()
        return True
    except Exception as e:
        st.error(f"Failed to send email: {e}")
        return False

st.title("Mashup Web Service")

singer_name = st.text_input("Singer Name", "Sharry Mann")
num_videos = st.number_input("# of videos", min_value=11, value=20, step=1)
duration = st.number_input("duration of each video (sec)", min_value=21, value=30, step=1)
email_id = st.text_input("Email Id", "psrana@gmail.com")

if st.button("Submit"):
    if not email_id or "@" not in email_id or "." not in email_id:
        st.error("Please enter a valid email address.")
    else:
        st.info("Processing your request. This may take a while as it downloads videos and processes audio...")
        
        output_mp3 = f"mashup_{singer_name.replace(' ', '_')}.mp3"
        
        if not os.path.exists(PROGRAM_FILE):
            st.error(f"{PROGRAM_FILE} not found. Please ensure it is in the same directory.")
        else:
            cmd = ["python", PROGRAM_FILE, singer_name, str(num_videos), str(duration), output_mp3]
            
            try:
                # Use subprocess to run the command line tool
                result = subprocess.run(cmd, capture_output=True, text=True)
                if result.returncode != 0:
                    st.error(f"Error generating mashup:\n{result.stderr}\n{result.stdout}")
                else:
                    # Create a zip file
                    zip_filename = output_mp3.replace('.mp3', '.zip')
                    with zipfile.ZipFile(zip_filename, 'w') as zipf:
                        zipf.write(output_mp3)
                    
                    st.info("Mashup generated! Sending email...")
                    if send_email(email_id, zip_filename):
                        st.success(f"Result file successfully sent to {email_id} in zip format!")
                    
                    # Cleanup generated files
                    if os.path.exists(output_mp3):
                        os.remove(output_mp3)
                    if os.path.exists(zip_filename):
                        os.remove(zip_filename)
            except Exception as e:
                st.error(f"An error occurred: {e}")

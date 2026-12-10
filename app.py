import streamlit as st
import pickle
import re
import os
import base64
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


# --------------------------------
# Load trained model
# --------------------------------

with open("spam_model.pkl", "rb") as file:
    model = pickle.load(file)

with open("vectorizer.pkl", "rb") as file:
    vectorizer = pickle.load(file)


# --------------------------------
# Page configuration
# --------------------------------

st.set_page_config(
    page_title="Email Spam Detection",
    page_icon="📧",
    layout="wide"
)

# --------------------------------
# Dark/Light Mode Toggle
# --------------------------------

if 'dark_mode' not in st.session_state:
    st.session_state.dark_mode = False

# Apply theme CSS
if st.session_state.dark_mode:
    theme_css = """
    <style>
    :root {
        color-scheme: dark;
    }
    body {
        background-color: #0e1117;
        color: #c9d1d9;
    }
    .stApp {
        background-color: #0e1117;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 2px;
    }
    .stTabs [aria-selected="true"] {
        color: #58a6ff;
    }
    .stButton>button {
        background-color: #238636;
        color: #ffffff;
    }
    .stButton>button:hover {
        background-color: #2ea043;
    }
    .stTextInput>div>div>input, .stTextArea>div>div>textarea {
        background-color: #161b22;
        color: #c9d1d9;
    }
    .stMetric {
        background-color: #161b22;
        padding: 10px;
        border-radius: 5px;
    }
    </style>
    """
else:
    theme_css = """
    <style>
    * {
        color: #24292f !important;
    }
    :root {
        color-scheme: light;
    }
    html, body, .stApp, .main, [data-testid="stAppViewContainer"] {
        background-color: #ffffff !important;
        color: #24292f !important;
    }
    p, span, div, h1, h2, h3, h4, h5, h6, label, li, a {
        color: #24292f !important;
    }
    .stMarkdown, .stMarkdown p, .stMarkdown span {
        color: #24292f !important;
    }
    .stWrite {
        color: #24292f !important;
    }
    .stWrite p, .stWrite span {
        color: #24292f !important;
    }
    .stText {
        color: #24292f !important;
    }
    .stSubheader {
        color: #24292f !important;
    }
    .stCaption {
        color: #24292f !important;
    }
    .stColumnContainer, [data-testid="column"] {
        color: #24292f !important;
    }
    .stColumnContainer p, .stColumnContainer span, [data-testid="column"] p, [data-testid="column"] span {
        color: #24292f !important;
    }
    .stExpander {
        color: #24292f !important;
    }
    .stExpander > div > button {
        color: #24292f !important;
    }
    .stExpander > div > button span {
        color: #24292f !important;
    }
    [data-testid="stExpanderDetails"] {
        color: #24292f !important;
    }
    [data-testid="stExpanderDetails"] p, [data-testid="stExpanderDetails"] span {
        color: #24292f !important;
    }
    .stMetric {
        background-color: #f6f8fa !important;
        color: #24292f !important;
    }
    .stMetric p, .stMetric span {
        color: #24292f !important;
    }
    .stButton>button {
        background-color: #238636;
        color: #ffffff;
    }
    .stButton>button:hover {
        background-color: #2ea043;
    }
    .stTextInput>div>div>input, .stTextArea>div>div>textarea {
        background-color: #ffffff !important;
        color: #24292f !important;
        border: 1px solid #d0d7de;
        caret-color: #24292f !important;
    }
    input[type="text"], textarea {
        background-color: #ffffff !important;
        color: #24292f !important;
        caret-color: #24292f !important;
    }
    input[type="text"]::placeholder, textarea::placeholder {
        color: #6e7681 !important;
    }
    input[type="text"]:focus, textarea:focus {
        background-color: #ffffff !important;
        color: #24292f !important;
        border-color: #0969da !important;
        outline: none !important;
    }
    .stTabs [aria-selected="true"] {
        color: #0969da;
    }
    [data-testid="stDividerContainer"] {
        background-color: #d0d7de !important;
    }
    .st-emotion-cache-1wmy9hl {
        color: #24292f !important;
    }
    </style>
    """

st.markdown(theme_css, unsafe_allow_html=True)


# --------------------------------
# Gmail API Setup
# --------------------------------

SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
TOKEN_FILE = "gmail_token.json"
CREDENTIALS_FILE = "credentials.json"


def authenticate_gmail():
    """Authenticate with Gmail API"""
    creds = None
    
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(CREDENTIALS_FILE):
                st.error("❌ credentials.json not found. Please set up OAuth credentials at https://console.cloud.google.com/")
                return None
            
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        
        with open(TOKEN_FILE, 'w') as token:
            token.write(creds.to_json())
    
    return creds


def fetch_emails(creds, max_results=5):
    """Fetch recent emails from Gmail"""
    try:
        service = build('gmail', 'v1', credentials=creds)
        results = service.users().messages().list(userId='me', maxResults=max_results).execute()
        messages = results.get('messages', [])
        
        emails = []
        for msg in messages:
            msg_data = service.users().messages().get(userId='me', id=msg['id'], format='full').execute()
            headers = msg_data['payload']['headers']
            
            subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
            sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown')
            
            # Extract body
            body = ''
            if 'parts' in msg_data['payload']:
                for part in msg_data['payload']['parts']:
                    if part['mimeType'] == 'text/plain':
                        data = part.get('body', {}).get('data', '')
                        if data:
                            body = base64.urlsafe_b64decode(data).decode('utf-8')
                        break
            else:
                data = msg_data['payload'].get('body', {}).get('data', '')
                if data:
                    body = base64.urlsafe_b64decode(data).decode('utf-8')
            
            emails.append({
                'id': msg['id'],
                'subject': subject,
                'sender': sender,
                'body': body[:500]  # Limit body length
            })
        
        return emails
    except Exception as e:
        st.error(f"Error fetching emails: {e}")
        return []


# --------------------------------
# Keyword extraction
# --------------------------------

def extract_keywords(text):
    words = re.findall(r"\b[a-zA-Z]{3,}\b", text.lower())
    common_spam_keywords = {
        "free", "winner", "won", "prize", "offer", "cash", "money",
        "urgent", "bonus", "click", "claim", "congratulations",
        "discount", "limited", "reward", "lottery", "investment", "guaranteed"
    }
    found_keywords = [word for word in words if word in common_spam_keywords]
    return list(set(found_keywords))


# --------------------------------
# Classify email
# --------------------------------

def classify_email(subject, body):
    """Classify email as spam or ham"""
    email_text = subject + " " + body
    email_vector = vectorizer.transform([email_text])
    prediction = model.predict(email_vector)[0]
    probabilities = model.predict_proba(email_vector)[0]
    
    return {
        'prediction': prediction,
        'ham_prob': probabilities[0],
        'spam_prob': probabilities[1],
        'keywords': extract_keywords(email_text)
    }


# --------------------------------
# Display classification result
# --------------------------------

def display_classification(subject, body, result):
    """Display email classification result"""
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.write(f"**Subject:** {subject}")
        st.write(f"**Preview:** {body[:200]}...")
    
    with col2:
        if result['prediction'] == 1:
            st.error("🚨 SPAM")
            st.metric("Confidence", f"{result['spam_prob']*100:.1f}%")
        else:
            st.success("✅ HAM")
            st.metric("Confidence", f"{result['ham_prob']*100:.1f}%")
    
    st.divider()


# --------------------------------
# Main App
# --------------------------------

# Top bar with title and toggle
col1, col2 = st.columns([1, 0.15])

with col1:
    st.title("📧 AI Email Spam Detector")

with col2:
    st.markdown("")
    st.markdown("")
    dark_mode = st.toggle("🌙 Dark", value=st.session_state.dark_mode)
    st.session_state.dark_mode = dark_mode

tab1, tab2 = st.tabs(["✏️ Manual Check", "📬 Gmail Inbox"])

# Tab 1: Manual Check
with tab1:
    st.write("Enter an email subject and message to check if it's spam.")
    
    subject = st.text_input("Email Subject", placeholder="Example: Congratulations! You won a prize")
    body = st.text_area("Email Content", placeholder="Paste the email content here...", height=200)
    
    if st.button("🔍 Check Email", key="manual_check"):
        if not subject.strip() and not body.strip():
            st.warning("Please enter an email subject or content.")
        else:
            result = classify_email(subject, body)
            
            st.subheader("Classification Result")
            display_classification(subject, body, result)
            
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("Confidence Scores")
                st.progress(float(result['spam_prob']))
                st.write(f"**Spam:** {result['spam_prob']*100:.2f}%")
                st.write(f"**Ham:** {result['ham_prob']*100:.2f}%")
            
            with col2:
                st.subheader("🔑 Detected Keywords")
                if result['keywords']:
                    st.write(", ".join(result['keywords']))
                else:
                    st.write("No common spam keywords detected.")


# Tab 2: Gmail Inbox
with tab2:
    st.write("Check your Gmail inbox for spam emails automatically.")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        if st.button("🔗 Connect to Gmail", key="connect_gmail"):
            st.session_state.gmail_creds = authenticate_gmail()
            if st.session_state.gmail_creds:
                st.success("✅ Connected to Gmail!")
    
    with col2:
        if st.button("🗑️ Disconnect", key="disconnect_gmail"):
            if os.path.exists(TOKEN_FILE):
                os.remove(TOKEN_FILE)
            st.session_state.gmail_creds = None
            st.success("Disconnected from Gmail")
    
    if 'gmail_creds' not in st.session_state:
        st.session_state.gmail_creds = None
    
    # Check if credentials exist in file
    if os.path.exists(TOKEN_FILE) or st.session_state.gmail_creds:
        if st.button("📥 Fetch Emails from Inbox", key="fetch_emails"):
            if st.session_state.gmail_creds is None:
                st.session_state.gmail_creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
            
            with st.spinner("Fetching emails..."):
                emails = fetch_emails(st.session_state.gmail_creds, max_results=10)
            
            if emails:
                st.success(f"Found {len(emails)} emails")
                
                for idx, email in enumerate(emails):
                    st.subheader(f"Email {idx + 1}")
                    result = classify_email(email['subject'], email['body'])
                    display_classification(email['subject'], email['body'], result)
                    
                    with st.expander("Details"):
                        st.write(f"**From:** {email['sender']}")
                        if result['keywords']:
                            st.write(f"**Keywords:** {', '.join(result['keywords'])}")
            else:
                st.info("No emails found in inbox")
    else:
        st.info("👆 Click 'Connect to Gmail' to get started")

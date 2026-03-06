"""
Generate Gmail OAuth Refresh Token
Run this script locally to generate a refresh token for Gmail API access
"""
import os
from google_auth_oauthlib.flow import InstalledAppFlow
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Gmail API scopes
SCOPES = [
    'https://www.googleapis.com/auth/gmail.modify',
    'https://www.googleapis.com/auth/gmail.send'
]

def generate_refresh_token():
    """Generate a refresh token using OAuth2 flow"""

    client_id = os.getenv('GOOGLE_CLIENT_ID')
    client_secret = os.getenv('GOOGLE_CLIENT_SECRET')

    if not client_id or not client_secret:
        print("ERROR: GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET must be set in .env file")
        return

    print("=" * 60)
    print("Gmail OAuth Token Generator")
    print("=" * 60)
    print(f"\nClient ID: {client_id}")
    print(f"Client Secret: {client_secret[:10]}...")
    print(f"\nScopes: {', '.join(SCOPES)}")
    print("\n" + "=" * 60)

    # Create the OAuth2 client configuration
    client_config = {
        "installed": {
            "client_id": client_id,
            "client_secret": client_secret,
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
            "redirect_uris": ["http://localhost"]
        }
    }

    try:
        # Run the OAuth flow
        print("\n[*] Starting OAuth2 flow...")
        print("[*] A browser window will open for authentication")
        print("[!] If the browser doesn't open, copy the URL from the console\n")

        flow = InstalledAppFlow.from_client_config(
            client_config,
            scopes=SCOPES
        )

        # This will open a browser window for authentication
        credentials = flow.run_local_server(port=0)

        print("\n" + "=" * 60)
        print("SUCCESS! Authentication completed")
        print("=" * 60)

        # Display the tokens
        print("\nYour Gmail OAuth Credentials:")
        print("-" * 60)
        print(f"\nAccess Token: {credentials.token[:50]}...")
        print(f"\nRefresh Token: {credentials.refresh_token}")
        print(f"\nToken URI: {credentials.token_uri}")
        print(f"\nClient ID: {credentials.client_id}")
        print(f"\nClient Secret: {credentials.client_secret}")

        print("\n" + "=" * 60)
        print("Add these to your Hugging Face Space Secrets:")
        print("=" * 60)
        print(f"\nGMAIL_CLIENT_ID={credentials.client_id}")
        print(f"GMAIL_CLIENT_SECRET={credentials.client_secret}")
        print(f"GMAIL_REFRESH_TOKEN={credentials.refresh_token}")
        print(f"GMAIL_TOKEN_URI={credentials.token_uri}")

        print("\n" + "=" * 60)
        print("Instructions:")
        print("=" * 60)
        print("1. Go to: https://huggingface.co/spaces/aamna-ashraf/hackathon-5")
        print("2. Click 'Settings' tab")
        print("3. Scroll to 'Repository secrets'")
        print("4. Add the above environment variables")
        print("\nDone! Your email channel will work after adding these secrets.")
        print("=" * 60)

    except Exception as e:
        print(f"\nERROR: {e}")
        print("\nTroubleshooting:")
        print("- Make sure your .env file has correct GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET")
        print("- Check that Gmail API is enabled in Google Cloud Console")
        print("- Verify the OAuth consent screen is configured")

if __name__ == "__main__":
    generate_refresh_token()

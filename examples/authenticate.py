'''
Authentication testing script.

This script is used to test the authentication service and obtain an auth token.
It can also be used with other testing scripts to authenticate and obtain an auth token.

Credentials are loaded by fip_creds.py, from FIP_* environment variables or
an optional local 'creds.py' file (see creds_example.py and the README in this
directory).

The token is persisted in a local file named 'auth_token.txt' for use in future service
requests.

Note that the token expiration time is assumed to be 60 minutes.
'''

import os
import time
from pyfip.authenticate_service import AuthenticateService
from fip_creds import CREDS

EXPIRATION_TIME = 3600  # 60 minutes in seconds

def get_auth_token():
    '''
    Return a valid auth token: the cached one in 'auth_token.txt' if it is less
    than EXPIRATION_TIME old, otherwise a newly requested one.  Returns None if
    authentication fails.
    '''
    if not os.path.exists('auth_token.txt'):
        print("No saved auth token found. Getting new token...")
        return get_new_auth_token()

    # token is treated as expired once the file is older than EXPIRATION_TIME
    age = time.time() - os.stat('auth_token.txt').st_mtime
    if age > EXPIRATION_TIME:
        print("Existing auth token expired. Getting new token...")
        return get_new_auth_token()

    print("Using existing stored auth token.")
    with open('auth_token.txt', 'r') as f:
        return f.read()

def get_new_auth_token():
    '''
    Request a new auth token from FIP and cache it in 'auth_token.txt'.
    Returns the token, or None if authentication fails.
    '''
    client = AuthenticateService(pfx_file=CREDS.enc_file, pfx_pswd=CREDS.password)

    auth_token, error = client.authenticate(company_guid=CREDS.guid, username=CREDS.uid, password=CREDS.pswd, org_id=CREDS.org_id)
    if error is not None:
        print(f"Authentication failed: {error}")
        return None

    # the token is a live credential: create the cache file readable by this user only
    fd = os.open('auth_token.txt', os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w') as f:
        f.write(auth_token)

    print("New auth token obtained and saved to auth_token.txt.")
    return auth_token

def main():
    auth_token = get_auth_token()
    if auth_token:
        print("Authentication OK.")

if __name__ == '__main__':
    main()

'''
This script demonstrates how to use the PingService and PingRequest classes from 
the pyfip library to send a ping request and receive a response.

The auth token comes from authenticate.py: a cached token in 'auth_token.txt' is
reused if it is still valid, otherwise a new one is requested.
'''
from pyfip.ping_service import PingService, PingRequest
from authenticate import get_auth_token
from fip_creds import CREDS

def main():

    ping = PingService(pfx_file=CREDS.enc_file,
                       pfx_pswd=CREDS.password)

    # get existing token, or request new one
    auth_token = get_auth_token()
    if not auth_token:
        print("Could not obtain an auth token.  Exiting.")
        return

    ping.set_auth_token(auth_token)

    request = PingRequest(text="Hello, World!")
    print("Sending ping request...")
    response, error = ping.send_ping(request)
    
    if error != None:
        print(error)
        return
    print("Received ping response: ", end='')
    print(response)

if __name__ == '__main__':
    main()
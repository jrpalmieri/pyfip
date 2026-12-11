'''
Template for local FIP credentials used by the example scripts.

Environment variables are the preferred way to supply credentials (see
fip_creds.py). If you'd rather keep them in a file, copy this one to
'creds.py' in this directory and fill in the values for an active
FoundationIP subscription:

    cp creds_example.py creds.py

'creds.py' is listed in .gitignore. Never commit real credentials or your
.pfx certificate file.
'''
class Creds:
    def __init__(self):
        # authentication information
        self.guid = 'Dummy-GUID'
        self.uid = 'Dummy-username'
        self.pswd = 'Dummy-Usr-Pswd'
        self.org_id = '000'

        # cert information
        self.enc_file = 'path/to/key.pfx'
        self.password = 'Dummy-cert-pswd'

CREDS = Creds()

'''
Loads FIP credentials for the example scripts.

Each value is read from an environment variable first. Any value not set in
the environment is taken from an optional local 'creds.py' file (copy
creds_example.py to creds.py to create one). The script exits with a
message listing anything still missing.

Environment variables:
    FIP_COMPANY_GUID   company GUID of the FIP instance
    FIP_USERNAME       FIP user name
    FIP_PASSWORD       FIP user password
    FIP_ORG_ID         organization ID of the FIP instance
    FIP_PFX_FILE       path to the .pfx certificate file
    FIP_PFX_PASSWORD   password for the .pfx certificate file
'''

import os
import sys
from types import SimpleNamespace

# attribute name -> environment variable
ENV_VARS = {
    'guid': 'FIP_COMPANY_GUID',
    'uid': 'FIP_USERNAME',
    'pswd': 'FIP_PASSWORD',
    'org_id': 'FIP_ORG_ID',
    'enc_file': 'FIP_PFX_FILE',
    'password': 'FIP_PFX_PASSWORD',
}


def load_creds():
    try:
        from creds import CREDS as file_creds
    except ImportError:
        file_creds = None

    values = {}
    for attr, env_var in ENV_VARS.items():
        values[attr] = os.environ.get(env_var) or getattr(file_creds, attr, None)

    missing = [ENV_VARS[attr] for attr, value in values.items() if not value]
    if missing:
        sys.exit(
            "Missing FIP credentials: " + ", ".join(missing) + "\n"
            "Set these environment variables, or copy creds_example.py to creds.py "
            "and fill in the values."
        )

    return SimpleNamespace(**values)


CREDS = load_creds()

# Examples

Runnable scripts that exercise the pyfip service clients against a live FoundationIP instance. They need a FIP Web Services subscription, user credentials, and the client certificate (`.pfx`) issued for your instance.

| Script | What it does |
|---|---|
| `authenticate.py` | Gets an auth token and caches it in `auth_token.txt` for 60 minutes |
| `ping.py` | Sends a test message to the Ping service |
| `contacts_crud.py` | Creates, reads, updates, and deletes a test person or organization |

> **Note:** `contacts_crud.py` writes test records to the FIP instance you connect to. Point it at a test instance, not production.

## Credentials

The scripts load credentials through `fip_creds.py`. Use either option below; values set in the environment take priority over `creds.py`.

**Option 1: environment variables (recommended)**

```bash
export FIP_COMPANY_GUID="your-company-guid"
export FIP_USERNAME="your-username"
export FIP_PASSWORD="your-password"
export FIP_ORG_ID="your-org-id"
export FIP_PFX_FILE="/path/to/certificate.pfx"
export FIP_PFX_PASSWORD="your-certificate-password"
```

**Option 2: a local `creds.py` file**

```bash
cp creds_example.py creds.py
```

Then edit `creds.py` with your values.

`creds.py`, `auth_token.txt`, and certificate/key files (`*.pfx`, `*.p12`, `*.pem`, `*.key`) are listed in `.gitignore`. Never commit them.

## Running

Install the library first (see the main README), then run the scripts from this directory:

```bash
cd examples
python authenticate.py
python ping.py
python contacts_crud.py
```

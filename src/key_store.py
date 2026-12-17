"""One-time local secret setup. Environment variables override OS credential store."""
import os
SERVICE="Kavach-BharatGen"
ACCOUNT="PARAM_API_KEY"

def read_key():
    saved=os.getenv("PARAM_API_KEY","").strip()
    if saved: return saved
    try:
        import keyring
        return (keyring.get_password(SERVICE,ACCOUNT) or "").strip()
    except Exception:
        return ""

def store_key(key):
    key=key.strip()
    if not key: raise ValueError("API key is empty.")
    import keyring
    keyring.set_password(SERVICE,ACCOUNT,key)
    if keyring.get_password(SERVICE,ACCOUNT)!=key:
        raise RuntimeError("Credential store could not verify the key.")

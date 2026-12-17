"""Run privately on your laptop. Never echoes the key or saves it inside the repo."""
import argparse
from getpass import getpass
from key_store import read_key,store_key

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--ensure",action="store_true")
    args=parser.parse_args()
    if args.ensure and read_key():
        print("BharatGen credentials available.")
        return
    key=getpass("Enter your BharatGen API key (hidden; one-time setup): ").strip()
    try:
        store_key(key)
        print("Key saved in the operating system credential store.")
    except Exception:
        print("Unable to save in the OS credential store. Set PARAM_API_KEY in Windows user environment variables instead, then reopen this window.")
        raise SystemExit(1)
if __name__=="__main__": main()

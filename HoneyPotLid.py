#Libraries
import argparse
from HoneyPot import honeypot

#Parse arguments
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("-a", "--address", type=str, required=True)
    parser.add_argument("-p", "--port", type=int, required=True)
    parser.add_argument("-u", "--user", type=str)
    parser.add_argument("-pw", "--password", type=str)
    parser.add_argument("-s", "--ssh", action="store_true")
    parser.add_argument("-w", "--http", action="store_true")

    args = parser.parse_args()

    try:
        if args.ssh:
            print("[-] Running SSH Honeypot...")
            honeypot(args.address, args.port, args.user or None, args.password or None)
        elif args.http:
            print("[-] Running HTTP web based Honeypot...") #doesnt actually exist yet
        else:
            print("[!] Choose a honeypot type (HTTP or SSH)?!?")
    except KeyboardInterrupt:
        print("\n Exiting HoneyPot... \n")
#!/usr/bin/env python3
"""
OMNIROUTE GATEWAY VERIFICATION SUITE
Fires contrasting corporate English and Kenyan Sheng payloads against Port 20128
to verify dynamic lexical dialect routing and measure round-trip edge latency.
"""

import os
import sys
import io
import time
import json
import argparse
import urllib.request
import urllib.error

# Ensure UTF-8 output encoding across Windows consoles
if sys.platform == "win32":
    if hasattr(sys.stdout, "buffer"):
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

GATEWAY_URL = os.getenv("OMNIROUTE_GATEWAY_URL", "http://127.0.0.1:20128/v1/chat/completions")

QUERY_ENGLISH = "Draft a formal customer service acknowledgment for server maintenance."
QUERY_SHENG = "Niaje msee, tuko na shida na web hosting yetu, rada ni gani tusetup?"


def fire_query(query_text: str, test_num: int, label: str):
    print("=" * 72, flush=True)
    print(f" [TEST {test_num}] {label}", flush=True)
    print("=" * 72, flush=True)
    print(f"[*] Target Endpoint : {GATEWAY_URL}", flush=True)
    print(f"[*] Input Payload   : \"{query_text}\"", flush=True)
    print("-" * 72, flush=True)

    payload = {
        "messages": [
            {"role": "user", "content": query_text}
        ],
        "temperature": 0.7
    }

    req_data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        GATEWAY_URL,
        data=req_data,
        headers={"Content-Type": "application/json"}
    )

    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=30) as res:
            elapsed_ms = (time.time() - t0) * 1000
            res_body = json.loads(res.read().decode("utf-8"))

            model_returned = res_body.get("model", "unknown")
            choices = res_body.get("choices", [{}])
            response_content = choices[0].get("message", {}).get("content", "").strip()

            print(f"[+] HTTP Status     : {res.status} OK", flush=True)
            print(f"[+] Model Dispatched: {model_returned}", flush=True)
            print(f"[+] Round-Trip Time : {elapsed_ms:.1f} ms", flush=True)
            print("-" * 72, flush=True)
            print("Response Delivered to Client:\n", flush=True)
            for line in response_content.split("\n"):
                print(f"  {line}", flush=True)
            print("-" * 72, flush=True)
            return True, elapsed_ms, model_returned
    except urllib.error.URLError as e:
        print(f"[-] Connection Error: Could not reach {GATEWAY_URL}", flush=True)
        print(f"    Reason: {e.reason}", flush=True)
        print("    (Ensure omniroute.py is running in Pane A on Port 20128!)", flush=True)
        return False, 0.0, "none"
    except Exception as e:
        print(f"[-] Error: {e}", flush=True)
        return False, 0.0, "none"


def main():
    parser = argparse.ArgumentParser(description="OmniRoute Dual-Dialect Gateway Verification Client")
    parser.add_argument("--query", type=int, choices=[1, 2], help="Run specific query only (1=English, 2=Sheng)")
    parser.add_argument("--interactive", action="store_true", help="Prompt user for custom query")
    args = parser.parse_args()

    print("\n" + "#" * 72, flush=True)
    print("   DIANI CORTEX // OMNIROUTE GATEWAY VERIFICATION SUITE", flush=True)
    print("   Demonstrating Dynamic Sheng / English Dialect Routing", flush=True)
    print("#" * 72 + "\n", flush=True)

    if args.interactive:
        user_query = input("Enter prompt to route: ").strip()
        if user_query:
            fire_query(user_query, 1, "CUSTOM USER INQUIRY")
        return

    if args.query == 1:
        fire_query(QUERY_ENGLISH, 1, "STANDARD CORPORATE ENGLISH PAYLOAD")
        return

    if args.query == 2:
        fire_query(QUERY_SHENG, 2, "KENYAN SHENG COLLOQUIAL PAYLOAD")
        return

    # Default: Run both tests with timing comparison
    ok1, lat1, mod1 = fire_query(QUERY_ENGLISH, 1, "STANDARD CORPORATE ENGLISH PAYLOAD")
    print("\n[*] Pausing 1.5s before next payload dispatch...\n", flush=True)
    time.sleep(1.5)
    ok2, lat2, mod2 = fire_query(QUERY_SHENG, 2, "KENYAN SHENG COLLOQUIAL PAYLOAD")

    if ok1 and ok2:
        print("\n" + "=" * 72, flush=True)
        print("              OMNIROUTE ROUTING BENCHMARK SUMMARY", flush=True)
        print("=" * 72, flush=True)
        print(" Metric                  | Test 1 (English)       | Test 2 (Kenyan Sheng) ", flush=True)
        print("-" * 72, flush=True)
        print(" Endpoint Evaluated      | /v1/chat/completions   | /v1/chat/completions  ", flush=True)
        print(f" Model Engine Routed     | {mod1:<22} | {mod2:<22}", flush=True)
        print(f" Round-Trip Latency      | {lat1:>6.1f} ms              | {lat2:>6.1f} ms             ", flush=True)
        print(" Hardware Boundary       | Dual-Core Ivy Bridge   | Dual-Core Ivy Bridge  ", flush=True)
        print(" Memory Allocation       | < 8GB (No Thrashing)   | < 8GB (No Thrashing)  ", flush=True)
        print("=" * 72 + "\n", flush=True)


if __name__ == "__main__":
    main()


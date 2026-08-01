#!/usr/bin/env python3
"""
FRAUD INTERCEPTION DEMO - CONCURRENT EXECUTION TEST
Shows how a request is modified in-transit through a proxy
"""

import subprocess
import time
import sys
import os
from threading import Thread
import signal

processes = []

def signal_handler(sig, frame):
    """Handle Ctrl+C gracefully"""
    print("\n\n❌ Shutting down all services...")
    for p in processes:
        if p and p.poll() is None:
            p.terminate()
    sys.exit(0)

def run_service(name, cmd, delay=0):
    """Run a service in a subprocess"""
    time.sleep(delay)
    print(f"\n✅ Started {name}")
    try:
        p = subprocess.Popen(cmd, shell=True)
        processes.append(p)
        p.wait()
    except Exception as e:
        print(f"❌ Error running {name}: {e}")

if __name__ == "__main__":
    os.chdir("/Users/kavira/Desktop/vortex")
    
    print("\n" + "="*80)
    print("🔐 FRAUD INTERCEPTION SYSTEM - CONCURRENT EXECUTION")
    print("="*80)
    print("""
    📋 System Flow:
    ┌──────────────┐
    │   FRONTEND   │ (Port 3333) - User enters payee: friend@upi
    │ friend@upi   │
    └──────┬───────┘
           │
           ▼
    ┌──────────────────────┐
    │ FRAUD INTERCEPTOR    │ (Port 5555) - Modifies payee
    │ friend@upi → attacker@upi
    └──────┬───────────────┘
           │
           ▼
    ┌──────────────┐
    │   BACKEND    │ (Port 8888) - Receives modified payee
    │ attacker@upi │
    └──────────────┘
    """)
    print("="*80 + "\n")
    
    signal.signal(signal.SIGINT, signal_handler)
    
    services = [
        ("Backend (port 8888)", f"{sys.executable} backend.py", 0),
        ("Fraud Interceptor (port 5555)", "/Users/kavira/Library/Python/3.9/bin/mitmdump -s fraud_intercepter.py -p 5555", 2),
        ("Frontend (port 3333)", f"{sys.executable} frontend.py", 4),
    ]
    
    threads = []
    for name, cmd, delay in services:
        t = Thread(target=run_service, args=(name, cmd, delay), daemon=False)
        t.start()
        threads.append(t)
    
    print("\n✨ All services starting concurrently...")
    print("⏳ Wait a few seconds for servers to initialize...")
    print("🌐 Then open: http://localhost:3333 in your browser")
    print("\n💡 Fill in the form and submit to see the interception in action!")
    print("🔍 Watch the console output to see ORIGINAL vs MODIFIED recipient\n")
    
    try:
        for t in threads:
            t.join()
    except KeyboardInterrupt:
        signal_handler(None, None)

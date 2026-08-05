#!/usr/bin/env python3
"""
LinkedIn CRM Setup - Check if everything is ready
"""

import os
import sys

print("="*70)
print("LINKEDIN CRM - SETUP CHECK")
print("="*70)

# Check current directory
current_dir = os.getcwd()
print(f"\n📁 Current Directory: {current_dir}")

# Check for required files
required_files = [
    'linkedin_connections.csv',
    'invitations_clean.csv',
    'linkedin_crm_fixed.py',
    'linkedin_query_fixed.py'
]

print("\n✅ Checking for required files:")
all_files_present = True
for filename in required_files:
    if os.path.exists(filename):
        file_size = os.path.getsize(filename)
        print(f"   ✓ {filename} ({file_size:,} bytes)")
    else:
        print(f"   ✗ {filename} - MISSING!")
        all_files_present = False

# Check Python packages
print("\n📦 Checking Python packages:")
try:
    import pandas
    print(f"   ✓ pandas (version {pandas.__version__})")
except ImportError:
    print("   ✗ pandas - NOT INSTALLED")
    print("      Run: pip3 install pandas")
    all_files_present = False

try:
    import numpy
    print(f"   ✓ numpy (version {numpy.__version__})")
except ImportError:
    print("   ✗ numpy - NOT INSTALLED")
    print("      Run: pip3 install numpy")
    all_files_present = False

if all_files_present:
    print("\n" + "="*70)
    print("🎉 SETUP COMPLETE! You're ready to run the LinkedIn CRM")
    print("="*70)
    print("\nTo start, run:")
    print("   python3 linkedin_query_fixed.py")
else:
    print("\n" + "="*70)
    print("⚠️  SETUP INCOMPLETE - Please fix the issues above")
    print("="*70)

# List all files in current directory
print("\n📂 All files in current directory:")
for item in os.listdir('.'):
    if os.path.isfile(item):
        print(f"   • {item}")

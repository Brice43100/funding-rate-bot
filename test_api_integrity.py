"""
Test API endpoint integrity and data structure
"""
import requests
import urllib3
import json

# Disable SSL warnings for self-signed cert
urllib3.disable_warnings()

base_url = 'https://localhost:5000'

print("=" * 60)
print("API INTEGRITY CHECK")
print("=" * 60)
print()

# Test each endpoint
endpoints = {
    '/api/status': 'Bot status',
    '/api/trades': 'Recent trades',
    '/api/positions': 'Open positions',
    '/api/performance': 'Performance metrics',
    '/api/funding_rates': 'Funding rates',
    '/api/health': 'Health check'
}

results = {}

for endpoint, description in endpoints.items():
    try:
        r = requests.get(base_url + endpoint, verify=False, timeout=5)
        data = r.json()
        results[endpoint] = {
            'status': r.status_code,
            'success': r.status_code == 200,
            'data_type': type(data).__name__,
            'data': data
        }
        print(f"[OK] {endpoint:25} [{r.status_code}] {description}")
    except Exception as e:
        results[endpoint] = {
            'status': 'ERROR',
            'success': False,
            'error': str(e)
        }
        print(f"[X] {endpoint:25} [ERROR] {str(e)[:50]}")

print()
print("=" * 60)
print("DATA STRUCTURE VALIDATION")
print("=" * 60)
print()

# Validate funding_rates structure
if results['/api/funding_rates']['success']:
    data = results['/api/funding_rates']['data']
    has_key = 'funding_rates' in data
    print(f"funding_rates endpoint:")
    print(f"  - Has 'funding_rates' key: {has_key} {'[OK]' if has_key else '[X] ISSUE'}")
    if has_key:
        fr_data = data['funding_rates']
        print(f"  - Type: {type(fr_data).__name__}")
        print(f"  - Count: {len(fr_data)}")
        if len(fr_data) > 0:
            print(f"  - Sample keys: {list(fr_data[0].keys())}")
    else:
        print(f"  [X] ISSUE: Response should be {{'funding_rates': [...]}}")
        print(f"  - Actual structure: {list(data.keys())}")
    print()

# Validate status structure
if results['/api/status']['success']:
    data = results['/api/status']['data']
    print(f"status endpoint:")
    print(f"  - Type: {type(data).__name__}")
    print(f"  - Keys: {list(data.keys())}")
    print()

# Validate trades structure
if results['/api/trades']['success']:
    data = results['/api/trades']['data']
    print(f"trades endpoint:")
    print(f"  - Type: {type(data).__name__}")
    print(f"  - Count: {len(data)}")
    if len(data) > 0:
        print(f"  - Sample keys: {list(data[0].keys())}")
    print()

# Validate performance structure
if results['/api/performance']['success']:
    data = results['/api/performance']['data']
    print(f"performance endpoint:")
    print(f"  - Type: {type(data).__name__}")
    print(f"  - Count: {len(data)}")
    if len(data) > 0:
        print(f"  - Sample keys: {list(data[0].keys())}")
    print()

# Validate positions structure
if results['/api/positions']['success']:
    data = results['/api/positions']['data']
    print(f"positions endpoint:")
    print(f"  - Type: {type(data).__name__}")
    print(f"  - Count: {len(data)}")
    if len(data) > 0:
        print(f"  - Sample keys: {list(data[0].keys())}")
    print()

print("=" * 60)
print("SUMMARY")
print("=" * 60)
success_count = sum(1 for r in results.values() if r['success'])
total_count = len(results)
print(f"Endpoints working: {success_count}/{total_count}")

if success_count == total_count:
    print("[OK] All endpoints accessible and returning data")
else:
    print("[X] Some endpoints have issues")
    for ep, result in results.items():
        if not result['success']:
            print(f"  - {ep}: {result.get('error', 'Unknown error')}")

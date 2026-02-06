import requests
import json

# Configuration
API_BASE = "http://127.0.0.1:8000"
EMAIL = "test@example.com"
PASSWORD = "test123"

def debug_case_data():
    try:
        # 1. Login
        print(f"Logging in as {EMAIL}...")
        login_resp = requests.post(f"{API_BASE}/api/auth/login", json={
            "username": EMAIL,
            "password": PASSWORD
        })
        
        if login_resp.status_code != 200:
            print(f"Login failed: {login_resp.text}")
            return

        token = login_resp.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        print("Login successful.")

        # 2. Fetch Cases
        print("Fetching cases...")
        cases_resp = requests.get(f"{API_BASE}/api/cases", headers=headers)
        
        if cases_resp.status_code != 200:
            print(f"Fetch cases failed: {cases_resp.text}")
            return

        data = cases_resp.json()
        cases = data.get("cases", [])
        
        print(f"Found {len(cases)} cases.")

        # 3. Inspect Analysis Data associated with the first case that has analysis
        for case in cases:
            if case.get("analysis"):
                print(f"\n--- Case ID: {case['id']} ---")
                analysis = case["analysis"]
                print("Analysis keys:", analysis.keys())
                print("Verdict field value:", analysis.get("verdict"))
                print("Verdict Prediction field value:", analysis.get("verdict_prediction"))
                print("Full Analysis JSON:")
                print(json.dumps(analysis, ensure_ascii=False, indent=2))
                return

        print("No cases with analysis found.")

    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    debug_case_data()

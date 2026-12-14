import requests

def scan_url(url):
    print(f"Scanning: {url}")
    payloads = {
        "SQL Injection": "' OR '1'='1",
        "XSS": "<script>alert(1)</script>"
    }

    results = []
    for vuln_name, payload in payloads.items():
        try:
            response = requests.get(url, params={"q": payload}, timeout=5)
            page_text = response.text.lower()

            if payload.lower() in page_text or "sql" in page_text:
                results.append({
                    "vulnerability": vuln_name,
                    "status": "FOUND",
                    "risk": "High",
                    "fix": "Use Prepared Statements / Input Validation"
                })
            else:
                results.append({
                    "vulnerability": vuln_name,
                    "status": "SAFE",
                    "risk": "Low",
                    "fix": "No action needed"
                })
        except Exception as e:
            results.append({
                "vulnerability": vuln_name,
                "status": "ERROR",
                "risk": str(e),
                "fix": "Check if target is running in lab"
            })
    return results

if __name__ == "__main__":
    test_url = input("Enter target URL (Lab only): ")
    report = scan_url(test_url)
    for r in report:
        print(r)

import urllib.request
import json
import ssl

BASE_URL = "https://e.lixiaocrm.com"
USER_TOKEN = "wxworka2fc2f5ff21f6436a6f58ef6dc0815cc"

url = f"{BASE_URL}/api/v2/leads?per_page=3&page=1&sort=created_at&order=desc"

auth_header = f"Token token={USER_TOKEN}, device=open_api, version_code=9.9.9"
headers = {
    "Content-Type": "application/json",
    "Accept": "application/json",
    "Authorization": auth_header,
    "X-LXY-PLATFORM": "lixiaoyun",
    "X-LXY-APP": "crm",
    "access-token": USER_TOKEN,
}

ctx = ssl.create_default_context()
req = urllib.request.Request(url, data=None, headers=headers, method="GET")
resp = urllib.request.urlopen(req, timeout=15, context=ctx)
body = resp.read().decode("utf-8")
data = json.loads(body)
print(f"Status: {resp.status}")
if data.get("code") == 0:
    leads = data["data"]["leads"]
    print(f"total_count: {data['data']['total_count']}")
    print(f"返回条数: {len(leads)}")
    print()
    for i, lead in enumerate(leads):
        print(f"========== [{i+1}] ==========")
        print(json.dumps(lead, ensure_ascii=False, indent=2))
        print()
else:
    print(f"Error: {json.dumps(data, ensure_ascii=False, indent=2)}")

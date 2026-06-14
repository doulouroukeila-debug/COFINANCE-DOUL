import urllib.request, json

BASE = "http://127.0.0.1:8000/api"

data = json.dumps({"username": "admin", "password": "admin123"}).encode()
req = urllib.request.Request(f"{BASE}/auth/login/", data=data, headers={"Content-Type": "application/json"})
resp = urllib.request.urlopen(req)
token = json.loads(resp.read())
print(f"Login: {resp.status} OK")

headers = {"Authorization": f"Bearer {token['access']}"}

req2 = urllib.request.Request(f"{BASE}/auth/profile/", headers=headers)
resp2 = urllib.request.urlopen(req2)
profile = json.loads(resp2.read())
print(f"Profile: {resp2.status} OK - {profile['first_name']} {profile['last_name']} ({profile['role']})")

req3 = urllib.request.Request(f"{BASE}/credits/requests/", headers=headers)
resp3 = urllib.request.urlopen(req3)
credits = json.loads(resp3.read())
print(f"Credits: {resp3.status} OK - {len(credits.get('results', credits))} requests")

req4 = urllib.request.Request(f"{BASE}/dashboard/", headers=headers)
resp4 = urllib.request.urlopen(req4)
dash = json.loads(resp4.read())
print(f"Dashboard: {resp4.status} OK - Credits: {dash['credits']['total']}, Open support: {dash['support']['open_conversations']}")

req5 = urllib.request.Request(f"{BASE}/insurance/products/", headers=headers)
resp5 = urllib.request.urlopen(req5)
prods = json.loads(resp5.read())
print(f"Insurance: {resp5.status} OK - {len(prods.get('results', prods))} products")

req6 = urllib.request.Request(f"{BASE}/notifications/", headers=headers)
resp6 = urllib.request.urlopen(req6)
notifs = json.loads(resp6.read())
print(f"Notifications: {resp6.status} OK - {notifs.get('unread_count', 0)} unread")

req7 = urllib.request.Request(f"{BASE}/chat/conversations/", headers=headers)
resp7 = urllib.request.urlopen(req7)
convos = json.loads(resp7.read())
print(f"Chat: {resp7.status} OK - {len(convos.get('results', convos))} conversations")

print("\nAll API endpoints verified successfully!")

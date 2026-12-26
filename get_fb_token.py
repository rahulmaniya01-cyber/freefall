"""Facebook Page ID અને લાંબા સમયનો Page Token મેળવવા (એક જ વાર).
Graph API Explorer માંથી user token લો (permissions: pages_show_list, pages_manage_posts,
pages_read_engagement, publish_video). પછી:
python get_fb_token.py <APP_ID> <APP_SECRET> <SHORT_USER_TOKEN> "<પેજનું નામ>" """
import sys, requests

app_id, app_secret, short, page_name = sys.argv[1:5]
G = "https://graph.facebook.com/v21.0"
long = requests.get(f"{G}/oauth/access_token", params={"grant_type": "fb_exchange_token", "client_id": app_id,
                    "client_secret": app_secret, "fb_exchange_token": short}).json()
if "access_token" not in long:
    sys.exit(f"ભૂલ: {long}")
pages = requests.get(f"{G}/me/accounts", params={"access_token": long["access_token"], "limit": 100}).json()
for p in pages.get("data", []):
    print("-", p["name"], p["id"])
    if p["name"].strip().lower() == page_name.strip().lower():
        print(f"\n✅ FB_PAGE_ID = {p['id']}\n✅ FB_PAGE_TOKEN = {p['access_token']}")
        break
else:
    print("\nપેજ નામ મેળ ખાતું નથી. ઉપરની યાદીમાંથી સાચું નામ વાપરો.")

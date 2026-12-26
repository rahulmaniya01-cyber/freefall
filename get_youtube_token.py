"""YouTube refresh token મેળવવા (એક જ વાર). બ્રાઉઝર-રીડાયરેક્ટ વગર, ફોન પરથી પણ ચાલે.
Google Cloud માં OAuth client બનાવતી વખતે પ્રકાર 'TVs and Limited Input devices' પસંદ કરવો.
ચલાવો:  python get_youtube_token.py <CLIENT_ID> <CLIENT_SECRET>"""
import sys, time, requests

cid, secret = sys.argv[1], sys.argv[2]
r = requests.post("https://oauth2.googleapis.com/device/code",
                  data={"client_id": cid, "scope": "https://www.googleapis.com/auth/youtube"}).json()
if "device_code" not in r:
    sys.exit(f"ભૂલ: {r}")
print(f"\n1) આ લિંક ખોલો: {r['verification_url']}\n2) આ કોડ નાખો: {r['user_code']}\n3) YouTube ચેનલવાળું Google account પસંદ કરી Allow કરો.\n")
while True:
    time.sleep(r.get("interval", 5))
    t = requests.post("https://oauth2.googleapis.com/token",
                      data={"client_id": cid, "client_secret": secret, "device_code": r["device_code"],
                            "grant_type": "urn:ietf:params:oauth:grant-type:device_code"}).json()
    if "refresh_token" in t:
        print("✅ આ YT_REFRESH_TOKEN છે (GitHub Secret માં મૂકો):\n\n" + t["refresh_token"])
        break
    if t.get("error") not in ("authorization_pending", "slow_down"):
        sys.exit(f"ભૂલ: {t}")

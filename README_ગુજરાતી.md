# રોજ ઓટો વિડિયો → YouTube + Facebook (સ્ટેપ બાય સ્ટેપ)

**શું થશે:** રોજ સવારે 7 વાગ્યે GitHub પોતે ચાલશે → Gemini (Google Search સાથે) ઓછી સ્ક્રિપ્ટ બનાવશે →
તમારો જ કોડ વિડિયો બનાવશે → YouTube (News Cartoon) અને Facebook (New Cartoon) પર
પૂરો વિડિયો + 2 જાહેરાત (Shorts/Reels) અપલોડ થશે. જાહેરાતના વર્ણનમાં પૂરા વિડિયોની સાચી લિંક આપમેળે આવે છે.

## સ્ટેપ 1: GitHub
1. github.com પર ખાતું બનાવો. **New repository** બનાવો (નામ: `sarkari-auto`).
2. આ zip ની બધી ફાઇલો (`.github` ફોલ્ડર સહિત) repository માં Upload કરો.
3. ફોટા: `sarkari-channel/library/` માં તમારા ફોટા મૂકો (નામ key જેવું, જેમ કે `aadhaar_card.jpg`).
   લોગો: `sarkari-channel/brand/logo.png` (YouTube) અને `sarkari-channel/brand-fb/logo.png` (Facebook).
   (Private repo માં મહિને 2000 મિનિટ મફત છે; રોજનો વિડિયો ~1 કલાક લે તો Public repo વધુ સલામત.)

## સ્ટેપ 2: Gemini key
aistudio.google.com → **Get API key**. આ `GEMINI_API_KEY` છે.

## સ્ટેપ 3: YouTube
1. console.cloud.google.com → નવો Project → **YouTube Data API v3** Enable કરો.
2. OAuth consent screen બનાવો (External), તમારું Gmail Test user તરીકે ઉમેરો અને **Publish app** કરો.
3. Credentials → Create → **OAuth client ID** → પ્રકાર **"TVs and Limited Input devices"**. `Client ID` અને `Client secret` મળશે.
4. Colab કે કમ્પ્યુટર પર: `python get_youtube_token.py <CLIENT_ID> <CLIENT_SECRET>`
   લિંક ખોલી કોડ નાખો અને Allow કરો. જે `refresh token` છપાય તે `YT_REFRESH_TOKEN` છે.
5. ⚠️ **મહત્વનું:** નવા API project થી અપલોડ થતા વિડિયો Google **ઑડિટ** ન થાય ત્યાં સુધી **ફક્ત private** રહે છે.
   YouTube API Services Audit ફોર્મ ભરવાનું રહેશે (support.google.com/youtube → "API Services Audit"). ત્યાં સુધી તમે Studio માંથી જાતે Public કરી શકો.

## સ્ટેપ 4: Facebook
1. developers.facebook.com → **Create App** (Business પ્રકાર). 
2. Graph API Explorer માં તમારા પેજનું user token બનાવો, permissions: `pages_show_list`, `pages_manage_posts`, `pages_read_engagement`, `publish_video`.
3. `python get_fb_token.py <APP_ID> <APP_SECRET> <SHORT_TOKEN> "New Cartoon"`
   → `FB_PAGE_ID` અને `FB_PAGE_TOKEN` છપાશે (લાંબા સમયનો).
4. અન્ય લોકો માટે વિડિયો દેખાય તે માટે App ને **Live** મોડમાં મૂકવી પડશે.

## સ્ટેપ 5: Secrets
Repository → **Settings → Secrets and variables → Actions → New repository secret**. આ 6 બનાવો:
`GEMINI_API_KEY`, `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`, `FB_PAGE_ID`, `FB_PAGE_TOKEN`

## સ્ટેપ 6: પહેલી ટેસ્ટ
1. **Actions → daily-video → Run workflow**: `dry_run = 1` રાખો (ફક્ત વિડિયો બને, અપલોડ નહીં).
2. પૂરું થાય એટલે નીચે **Artifacts → output** ડાઉનલોડ કરી વિડિયો જુઓ.
3. બરાબર લાગે તો ફરી Run કરો: `dry_run = 0`, `publish = private`. બંને પર private/unpublished અપલોડ થશે.
4. બધું સારું હોય તો Settings → Variables માં `PUBLISH = public` મૂકો. હવે રોજ આપમેળે public થશે.

## રોજના વિષય
`topics.txt` માં એક લીટીમાં એક વિષય લખો. રોજ ઉપરથી પહેલો વપરાયા વગરનો લેવાશે. યાદી ખૂટે તો "સરકારી ભરતી" નો ડિફોલ્ટ વિષય.
ખાસ વિષય માટે Run workflow માં `topic` ભરો.

## ધ્યાન રાખવા જેવું
- AI ની સ્ક્રિપ્ટમાં તારીખ/ફીસની ભૂલ શક્ય છે. શરૂઆતમાં `private` રાખી જોતા રહો. જાહેર કરેલા વિડિયોમાં ખોટી જાણકારી જાય તે તમારી જવાબદારી છે.
- GitHub ના રોજના શેડ્યૂલમાં 10-30 મિનિટ મોડું થઈ શકે.
- edge-tts (Microsoft અવાજ) GitHub સર્વર પર ક્યારેક ન ચાલે; ન ચાલે તો Actions ના log માં "અવાજ બનતો નથી" દેખાશે.
- ફોટા `library/` માં ન હોય તો કોડ સાદું કાર્ડ બનાવે છે; ફોટા ઉમેરતા વિડિયો વધુ સારા બનશે.

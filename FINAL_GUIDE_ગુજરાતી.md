# FINAL માર્ગદર્શિકા (સરળ ગુજરાતી)

## ભાગ A: કોડ બદલવાની રીત (એક જ વાર)
1. GitHub ઍપ/બ્રાઉઝરમાં repo `auto-video` ખોલો.
2. જૂની `pack.zip` હોય તો તે ખોલી 🗑 દબાવી Commit. (ફક્ત pack.zip; `.github` ક્યારેય નહીં.)
3. **Add file → Upload files** → નવી `pack.zip` પસંદ કરો → **Commit changes**.
4. `.github/workflows/daily.yml` ખોલો → ✏️ → બધું select કરી કાઢી નાખો → `daily.yml.txt` નું આખું લખાણ paste → **Commit changes**.
5. **Actions → video → Run workflow** (`dry_run` = 1). pack.zip આપમેળે ખુલી જશે.

## ભાગ B: લોગો અને બેનર
- YouTube: ફાઇલ નામ `logo.png` અને `banner.png` → ફોલ્ડર `sarkari-channel/brand/`
- Facebook: ફાઇલ નામ `logo.png` અને `banner.png` → ફોલ્ડર `sarkari-channel/brand-fb/`
- રીત: repo માં ફોલ્ડર સુધી જાઓ (sarkari-channel → brand) → **Add file → Upload files** → ગેલેરી/Drive ફાઇલ પસંદ → Commit.
- નામ બરાબર નાના અક્ષરમાં `logo.png` હોવું જોઈએ (`.jpg` પણ ચાલે).
- ચેનલ પર લોગો/બેનર બદલવા: YouTube Studio → Customization → Branding અને Facebook પેજ → Edit માં જાતે એક વાર અપલોડ કરો (એ API થી ઓટો નથી થતું).

## ભાગ C: દસ્તાવેજના ફોટા કેવી રીતે સેવ કરવા
1. નીચેની યાદીમાંથી જોઈતા ફોટાનું **ફાઇલ નામ** બરાબર એ જ રાખો (નાના અંગ્રેજી અક્ષર, `_` સાથે). દા.ત. `aadhaar_card.jpg`.
2. ફોન ના Files ઍપમાં ફોટા પર લાંબો દબાવો → Rename → નામ બદલો.
3. repo → `sarkari-channel/library/` ખોલો → **Add file → Upload files** → બધા ફોટા → Commit.
4. ફોર્મેટ: jpg, png કે webp. ફોટો આડો (landscape) અને ઠીક-ઠાક મોટો રાખો.
5. ⚠️ સલામતી: ફોટામાં સાચો નંબર, નામ, QR, ફોટો ન દેખાય. નમૂના/કાલ્પનિક વિગત અથવા ઢાંકેલી (blur) વિગત વાપરો.
6. library માં ફોટો હોય તો તે જ વપરાય; AI ફોટો ફક્ત ખૂટતા માટે બને.

### ફાઇલ નામ યાદી (ફોટો જે નામથી સેવ કરવો)
| ફાઇલ નામ | શેનો ફોટો |
|---|---|
| aadhaar_card | આધાર કાર્ડ આગળ |
| co_address | આધાર પાછળનો ભાગ (પતો) |
| pan_card | પૅન કાર્ડ |
| voter_id | વોટર આઈડી |
| passport | પાસપોર્ટ |
| driving_licence | ડ્રાઇવિંગ લાઇસન્સ |
| ration_card | રાશન કાર્ડ |
| bank_passbook | બેંક પાસબુક |
| electricity_bill | લાઇટ બિલ |
| birth_certificate | જન્મ પ્રમાણપત્ર |
| marriage_certificate | લગ્ન પ્રમાણપત્ર |
| gazette | રાજપત્ર |
| affidavit | સોગંદનામું |
| app_screen | આધાર ઍપ સ્ક્રીન |
| phone_number | મોબાઇલ નંબર અપડેટ |
| otp_face | OTP / ચહેરા સ્કેન |
| center | આધાર કેન્દ્ર |
| docs_original | મૂળ દસ્તાવેજ આપતા |
| appointment | અપોઇન્ટમેન્ટ પેજ |
| new_home | નવું ઘર |
| baby_aadhaar | બાળ આધાર |
| parents_child | માતા-પિતા અને બાળક |
| child_biometric | બાળકનું બાયોમેટ્રિક |
| slip_urn | પાવતી (URN) |
| status_check | સ્ટેટસ ચેક પેજ |
| scam_warning | ઠગાઈથી સાવધાન |
| pan_form | પૅન ફોર્મ |
| portal_site | આયકર પોર્ટલ |
| e_pan_pdf | ઈ-પૅન |
| digilocker | ડિજિલોકર |
| receipt_warning | રસીદ |
| app_services | આધાર ઍપ સર્વિસ |
| hof_family | પરિવાર સભ્ય (HoF) |
| aadhaar_otp | આધાર OTP SMS |
| pan_inoperative | નિષ્ક્રિય પૅન |
| pan_correction | પૅન સુધારો |
| minor_pan | બાળકનું પૅન |
| pan_aadhaar_link | પૅન-આધાર લિંક |
| up_portal | UPSC પોર્ટલ |
| up_notice | UPSC નોટિસ |
| rbi_portal | RBI ભરતી પોર્ટલ |
| job_photo_sign | ફોટો-સહી અપલોડ |

નવા વિષયમાં બીજા ફોટા જોઈએ તો હું દર વખતે નવી યાદી આપીશ: ફોલ્ડર `sarkari-channel/output/script-તારીખ.json` ની અંદર `photos` ભાગ અને Actions ના log માં "આ ફોટા નથી મળ્યા" લીટી જુઓ.

## ભાગ D: Secrets અને Variables
Settings → Secrets and variables → Actions.
- **Name** ખાનામાં ફક્ત અંગ્રેજી અક્ષર/આંકડા/`_` (સ્પેસ નહીં). **Secret** ખાનામાં કિંમત.
- Secrets: GEMINI_API_KEYS, PEXELS_API_KEY (વૈકલ્પિક), OPENAI_API_KEY (વૈકલ્પિક), YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN, FB_PAGE_ID, FB_PAGE_TOKEN
- Variables ટેબ: `AUTO_UPLOAD` = `private`; `PUBLISH_TIMES` = `10:00,19:00` (પછી જ્યારે ઓટો સમયે જાહેર કરવું હોય ત્યારે AUTO_UPLOAD = schedule).

## ભાગ E: YouTube જોડવું (કોડ ફોન માટે workflow થી)
1. ફોન બ્રાઉઝરમાં console.cloud.google.com → ઉપર Project → **New Project** → નામ `newcartoon` → Create.
2. ડાબા મેનુ **APIs & Services → Library** → "YouTube Data API v3" શોધો → **Enable**.
3. **OAuth consent screen** (Google Auth platform) → Get started → App name `NewCartoon`, Email તમારું → Audience **External** → Create.
4. Audience/Publishing status: **Publish app** (In production) કરો. (Testing માં રાખશો તો ટોકન 7 દિવસમાં બંધ થશે.) વેરિફિકેશન ન માંગે તો ઠીક.
5. **Credentials → Create credentials → OAuth client ID** → Application type: **TVs and Limited Input devices** → Create.
6. મળેલા **Client ID** અને **Client secret** ને GitHub Secrets માં `YT_CLIENT_ID` અને `YT_CLIENT_SECRET` નામે સેવ કરો.
7. repo માં **Add file → Create new file** → નામ: `.github/workflows/tokens.yml` → `tokens.yml.txt` નું લખાણ paste → Commit.
8. **Actions → tokens → Run workflow** → which = youtube → Run.
9. ચાલતી run ખોલો → step "YouTube token" ખોલો → ત્યાં લિંક (google.com/device) અને કોડ દેખાશે. લિંક ખોલી કોડ નાખો, YouTube ચેનલવાળું Google ખાતું પસંદ કરો, "Advanced → Go to NewCartoon (unsafe)" પછી Allow.
10. થોડી સેકન્ડમાં log માં લાંબો **refresh token** છપાશે. તે copy કરી Secret `YT_REFRESH_TOKEN` માં મૂકો. પછી એ run ને "… → Delete workflow run" કરી દો.
11. ⚠️ Google ની ઑડિટ વગર API થી અપલોડ થયેલા વિડિયો private જ રહે છે. અમે અત્યારે private જ રાખીએ છીએ; YouTube Studio માં જઈને તમારા સમયે Public/Schedule કરો.

## ભાગ F: Facebook જોડવું
1. developers.facebook.com → Log in (પેજના admin ખાતા સાથે) → **My Apps → Create App** → Use case: Other → Type: **Business** → નામ `NewCartoon`.
2. App settings → Basic માંથી **App ID** અને **App Secret** (Show) → Secrets: `FB_APP_ID`, `FB_APP_SECRET`.
3. ઉપર **Tools → Graph API Explorer**. Meta App પસંદ કરો → Permissions માં ઉમેરો: `pages_show_list`, `pages_manage_posts`, `pages_read_engagement`, `publish_video` → **Generate Access Token** → Allow (તમારું પેજ પસંદ કરો).
4. મળેલા ટોકનને Secret `FB_SHORT_TOKEN` માં સેવ કરો.
5. **Actions → tokens → Run workflow** → which = facebook. log માં `FB_PAGE_ID` અને `FB_PAGE_TOKEN` છપાશે → બંનેને Secrets માં મૂકો. Run delete કરો.
6. App ને **Live** મોડમાં મૂકો (App settings માં ટોગલ; Privacy Policy URL માંગે તો કોઈ સાદું પેજ આપો).
7. ટેસ્ટ: Actions → video → Run workflow → upload = private. Facebook પર વિડિયો ડ્રાફ્ટ/અપ્રકાશિત (Publishing tools → Unpublished) માં દેખાશે; ત્યાંથી તમારા સમયે Publish કરો.

## ભાગ G: મહત્વની ચેતવણી
- Facebook/YouTube ના નિયમો બદલાય છે; કોઈ સ્ટેપમાં અલગ સ્ક્રીન આવે તો સ્ક્રીનશોટ મોકલો.
- આ વિષયો હું અહીંથી જાતે ટેસ્ટ કરી શકતો નથી (નેટવર્ક બંધ); પહેલી વાર private થી ચલાવો.

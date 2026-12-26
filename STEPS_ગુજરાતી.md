# ફાઇનલ સ્ટેપ (ફોન પરથી)

## A. એક વાર સેટઅપ
1. GitHub `auto-video` → Code → "+" → "Upload files" → `pack.zip` → "Commit changes".
2. `.github/workflows/daily.yml` ફાઇલ ખોલી ✏️ દબાવો, બધું કાઢી `daily.yml.txt` નું (ચેટમાં આપેલું) લખાણ પેસ્ટ કરો → "Commit changes".
3. લોગો-બેનર-ફોટા (Drive → sarkari-channel માંથી ડાઉનલોડ કરી GitHub માં અપલોડ):
   - `brand/logo.png`, `brand/banner.png`  → GitHub ફોલ્ડર `sarkari-channel/brand` (News Cartoon, YouTube)
   - `brand-fb/logo.png`, `brand-fb/banner.png` → GitHub ફોલ્ડર `sarkari-channel/brand-fb` (New Cartoon, Facebook)
   - `library/*.jpg` (તમારા ઓરીજનલ નમૂના ફોટા) → GitHub ફોલ્ડર `sarkari-channel/library`
   ફોલ્ડરમાં જવા: Code ખોલી `sarkari-channel` → `brand` દબાવો → "+" → "Upload files".
4. Secrets (Settings → Secrets and variables → Actions): GEMINI_API_KEY (કે GEMINI_API_KEYS = ઘણી key કૉમા થી), PEXELS_API_KEY (pexels.com/api, મફત), અને પછી YT_* અને FB_* ચાવીઓ (README ના સ્ટેપ 3, 4).

## B. રોજનું કામ
- વિડિયો બનાવવા: Actions → video → Run workflow → action = make, upload = no → Run.
  (વિડિયો Release માં સચવાય છે. રોજ સવારે 7 વાગ્યે આપમેળે પણ બને છે.)
- જોવા: Code → જમણે "Releases" → છેલ્લો video-... → mp4 ડાઉનલોડ.
- અપલોડ તમે કહો ત્યારે: Actions → video → Run workflow → action = publish, privacy = private કે public → Run.
- નવી સ્ક્રિપ્ટ: NAVI_SCRIPT_KEVI_RITE_ઉમેરવી.md

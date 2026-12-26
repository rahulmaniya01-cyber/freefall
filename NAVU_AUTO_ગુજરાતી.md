# નવું: બધું ઓટો (ફોટા + વર્ણન + અપલોડ + રોજ 2 વિડિયો)

## રોજ શું થશે
- સવારે 7:00 (IST) અને બપોરે 2:00 (IST) — બે વિષય પર વિડિયો + 2-2 જાહેરાત વિડિયો આપમેળે બને.
- વિષય, ટાઇટલ, વર્ણન, ટેગ, જાહેરાતનો લખાણ — Gemini પોતે લખે (Google Search થી તાજી માહિતી).
- ફોટા: તમારી library → સરકારી સાઇટનો સાચો સ્ક્રીનશોટ → AI ફોટો (Gemini; ઇચ્છો તો OpenAI) → Pexels → સાદું કાર્ડ.
- આધાર/PAN જેવા દસ્તાવેજના AI ફોટા ફક્ત કાલ્પનિક સાદા ચિત્ર હશે (સાચા નંબર/લોગો વગર).
- અપલોડ: YouTube + Facebook પર બધી વિગત સાથે. સમય તમે નક્કી કરો.

## તમારે એક જ વાર કરવાનું
1. GitHub repo → Settings → Secrets and variables → Actions → **Secrets**:
   - GEMINI_API_KEYS  (ઘણી key અલ્પવિરામ , થી જુદી લખો — જુદા ઇ-મેલની key)
   - PEXELS_API_KEY (વૈકલ્પિક, મફત)
   - OPENAI_API_KEY (વૈકલ્પિક; ChatGPT ઍપ અલગ છે, આ API ની અલગ પેઇડ key છે)
   - YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN, FB_PAGE_ID, FB_PAGE_TOKEN (README માં સ્ટેપ)
2. એ જ પેજ પર **Variables** ટેબ → New repository variable:
   - `AUTO_UPLOAD` = `schedule`  (પહેલા `private` થી ટેસ્ટ કરો; `no` = અપલોડ નહીં)
   - `PUBLISH_TIMES` = `10:00,19:00`  (પહેલા વિષયનો સમય, બીજા વિષયનો સમય — ભારતીય સમય)
3. લોગો: `sarkari-channel/brand/logo.png`, બેનર `banner.png`; Facebook માટે `sarkari-channel/brand-fb/`. તમારા જૂના ફોટા `sarkari-channel/library/` માં.

## સમય બદલવો
Variables માં `PUBLISH_TIMES` બદલો, દા.ત. `09:30,20:00`.

## ધ્યાન રાખો
- YouTube નો API પ્રોજેક્ટ audit વગર હોય તો વિડિયો private જ રહે છે (Google નો નિયમ). 
- Facebook શેડ્યૂલ ઓછામાં ઓછું 10 મિનિટ આગળ હોવું જોઈએ.
- જો Google Search વગર સ્ક્રિપ્ટ બને તો આપમેળે private રહેશે.
- AI ની લખેલી તારીખ/ફી હંમેશા સરકારી સાઇટથી ચકાસવી સારી.
- Gemini ની મફત limit માં ફોટા ન બને તો Pexels/સાદું કાર્ડ આવે; વિડિયો અટકતો નથી.

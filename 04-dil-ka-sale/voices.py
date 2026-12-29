"""Records every line into voices/<id>.mp3 with edge-tts. "Lokr" is written as it sounds in Hindi.
Run: "$HOME/Desktop/AI Video/.venv/bin/python" voices.py [id ...]"""
import asyncio, os, sys
import edge_tts
HERE = os.path.dirname(os.path.abspath(__file__))
ANCHOR, MAN = "hi-IN-SwaraNeural", "hi-IN-MadhurNeural"
AVA, EMMA, BRIAN, MANOHAR = "en-US-AvaMultilingualNeural", "en-US-EmmaMultilingualNeural", "en-US-BrianMultilingualNeural", "mr-IN-ManoharNeural"
LINES = {   # id: (voice, rate %, pitch Hz, text)
    "a0": (ANCHOR, -4, -16, "आपके दिल में, बहुत पुराना माल पड़ा है।"),
    "a1": (ANCHOR, 16, 14, "सेल! सेल! सेल! साल ख़त्म, दिल का स्टॉक ख़त्म करो!"),
    "c1": (BRIAN, 4, 14, "तीन साल से पैक है! खोला ही नहीं!"),
    "c2": (AVA, 4, 5, "रूममेट की मैगी, मैंने खाई थी।"),
    "c3": (MAN, 12, -14, "मेरी पार्किंग में, फिर गाड़ी!"),
    "l1": (ANCHOR, 16, 12, "लॉकर पे डालो! ना नाम, ना प्रोफ़ाइल, चौबीस घंटे में माल गायब!"),
    "s1": (ANCHOR, 16, 10, "बायो में लिंक खोलो।"),
    "s2": (ANCHOR, 16, 10, "इंस्टॉल करो।"),
    "s3": (ANCHOR, 10, 16, "दाम? ज़ीरो!"),
    "w1": (MANOHAR, 16, 0, "दुकान सिर्फ़ ग्रेटर नोएडा में!"),
    "w2": (MANOHAR, 16, 0, "बाकी शहर? ऐप में वेटलिस्ट!"),
    "e1": (ANCHOR, 14, 12, "चार दिन बाकी! आपके दिल में क्या पड़ा है? कमेंट करो!"),
    "e2": (ANCHOR, 10, 6, "लिंक बायो में है!"),
}
async def rec(k):
    v, r, p, text = LINES[k]; f = f"{HERE}/voices/{k}.mp3"
    for i in range(5):                                  # the service drops requests now and then
        try:
            await edge_tts.Communicate(text, v, rate=f"{r:+d}%", pitch=f"{p:+d}Hz").save(f)
            if os.path.getsize(f) > 3000: return
        except Exception as e: err = e
        await asyncio.sleep(1 + i)
    raise SystemExit(f"{k} failed: {err}")
async def main(ids):
    for i in range(0, len(ids), 4): await asyncio.gather(*map(rec, ids[i:i + 4]))
asyncio.run(main(sys.argv[1:] or list(LINES)))

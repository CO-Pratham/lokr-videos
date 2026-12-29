"""Records every line into voices/<id>.mp3 with edge-tts. "Lokr" is written as it sounds in Hindi.
Run: "$HOME/Desktop/AI Video/.venv/bin/python" voices.py [id ...]"""
import asyncio, os, sys
import edge_tts
HERE = os.path.dirname(os.path.abspath(__file__))
ANCHOR, MAN = "hi-IN-SwaraNeural", "hi-IN-MadhurNeural"
AVA, EMMA, BRIAN, MANOHAR = "en-US-AvaMultilingualNeural", "en-US-EmmaMultilingualNeural", "en-US-BrianMultilingualNeural", "mr-IN-ManoharNeural"
LINES = {   # id: (voice, rate %, pitch Hz, text)
    "a0": (ANCHOR, -2, -14, "साल का आख़िरी एग्ज़ाम, शुरू होता है अब।"),
    "a1": (ANCHOR, 12, 6, "पेपर है, दिल की बात! और नाम लिखना, मना है!"),
    "q1": (ANCHOR, 12, 2, "सवाल एक! क्रश को बताया?"),
    "r1": (BRIAN, 4, 16, "मैम, ये आउट ऑफ़ सिलेबस है!"),
    "q2": (ANCHOR, 12, 2, "सवाल दो! रूममेट का चार्जर किसने लिया?"),
    "r2": (AVA, 6, 8, "मैंने नहीं! मेरी फ्रेंड ने!"),
    "q3": (ANCHOR, 12, 2, "सवाल तीन! एक्स का स्टेटस देखा?"),
    "r3": (MAN, 6, -6, "बस, सत्रह बार!"),
    "l1": (ANCHOR, 14, 10, "जवाब लॉकर पे लिखो! ना नाम, ना प्रोफ़ाइल, चौबीस घंटे में कॉपी गायब!"),
    "s1": (ANCHOR, 16, 10, "बायो में लिंक खोलो।"),
    "s2": (ANCHOR, 16, 10, "इंस्टॉल करो।"),
    "s3": (ANCHOR, 10, 16, "फ़ीस? ज़ीरो!"),
    "w1": (MANOHAR, 16, 0, "एग्ज़ाम सेंटर, सिर्फ़ ग्रेटर नोएडा!"),
    "w2": (MANOHAR, 16, 0, "बाकी शहर? ऐप में वेटलिस्ट!"),
    "e1": (ANCHOR, 14, 12, "दो दिन बाकी! आप किस सवाल में फेल हो? कमेंट करो!"),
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

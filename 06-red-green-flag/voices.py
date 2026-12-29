"""Records every line into voices/<id>.mp3 with edge-tts. "Lokr" is written as it sounds in Hindi.
Run: "$HOME/Desktop/AI Video/.venv/bin/python" voices.py [id ...]"""
import asyncio, os, sys
import edge_tts
HERE = os.path.dirname(os.path.abspath(__file__))
JUDGE, FRIEND = "hi-IN-SwaraNeural", "hi-IN-MadhurNeural"
LINES = {   # id: (voice, rate %, pitch Hz, text)
    "h0": (JUDGE, 14, 4, "रेड फ़्लैग, या ग्रीन फ़्लैग?"),
    "h1": (JUDGE, 14, 4, "तीन सिचुएशन। एक सेकंड में फ़ैसला!"),
    "f1": (JUDGE, 12, 2, "एक! रूममेट ने बिना पूछे तुम्हारी मैगी खा ली।"),
    "v1": (FRIEND, 8, -4, "रेड फ़्लैग!"),
    "f2": (JUDGE, 12, 2, "दो! दोस्त ने रात के दो बजे तुम्हारी बात सुनी, बिना जज किए।"),
    "v2": (FRIEND, 8, -4, "ग्रीन फ़्लैग!"),
    "f3": (JUDGE, 12, 2, "तीन! एक्स का स्टेटस, रात को, सत्रहवीं बार देखा।"),
    "v3": (FRIEND, 8, -4, "रेड फ़्लैग! पर हम जज नहीं करते।"),
    "c1": (JUDGE, 14, 8, "आपका फ़ैसला? कमेंट करो!"),
    "l1": (JUDGE, 14, 8, "और जो बात ग्रुप में नहीं बोल सकते, वो लॉकर पे लिखो! ना नाम, ना प्रोफ़ाइल, चौबीस घंटे में गायब!"),
    "e1": (JUDGE, 12, 6, "लॉकर। लिंक बायो में है!"),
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

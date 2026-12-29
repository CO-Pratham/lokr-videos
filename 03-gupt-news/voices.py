"""Records every line into voices/<id>.mp3 with edge-tts. "Lokr" is written as it sounds in Hindi.
Run: "$HOME/Desktop/AI Video/.venv/bin/python" voices.py [id ...]"""
import asyncio, os, sys
import edge_tts
HERE = os.path.dirname(os.path.abspath(__file__))
ANCHOR, MAN = "hi-IN-SwaraNeural", "hi-IN-MadhurNeural"
AVA, EMMA, BRIAN, MANOHAR = "en-US-AvaMultilingualNeural", "en-US-EmmaMultilingualNeural", "en-US-BrianMultilingualNeural", "mr-IN-ManoharNeural"
LINES = {   # id: (voice, rate %, pitch Hz, text)
    "a0": (ANCHOR, -4, -14, "ग्रेटर नोएडा में, किसी ने सब बोल दिया।"),
    "a1": (ANCHOR, 18, 12, "ब्रेकिंग न्यूज़!"),
    "r1": (MAN, 25, 5, "हॉस्टल में मैगी चोरी!"),
    "c1": (AVA, 6, 5, "कॉलेज में फ़र्स्ट ईयर के लड़के को, सीनियर पसंद आ गई!"),
    "c2": (BRIAN, 0, 18, "मैम बोल दिया! गलती से!"),
    "r3": (MANOHAR, 25, 5, "और सोसाइटी में, पूरा घी गायब!"),
    "d1": (ANCHOR, 20, 8, "आज की बड़ी बहस! घी किसने खाया?"),
    "dA": (EMMA, 20, 5, "मैंने नहीं खाया! पड़ोसी से पूछो!"),
    "dB": (MAN, 25, -12, "पहले सबूत दिखाओ!"),
    "dC": (ANCHOR, 25, 60, "म्याऊँ! मैं तो डाइट पर हूँ!"),
    "x1": (EMMA, 25, 20, "झूठ! सब झूठ बोल रहे हैं!"),
    "x2": (MAN, 30, 10, "अरे मेरी बात तो सुनिए!"),
    "x3": (ANCHOR, 30, 60, "म्याऊँ म्याऊँ! म्याऊँ!"),
    "d2": (ANCHOR, 10, 15, "शांत हो जाइए!"),
    "d3": (ANCHOR, 20, 5, "कमेंट में बताइए! ए, बी, या सी?"),
    "v1": (MAN, 25, 12, "रुको! सीसीटीवी फुटेज आ गई!"),
    "v2": (ANCHOR, 12, 22, "ये, ये फुटेज नकली है!"),
    "v3": (ANCHOR, 10, 60, "म्याऊँ!"),
    "l1": (ANCHOR, 12, 0, "ये नोट किसने लिखा?"),
    "l2": (ANCHOR, 12, 0, "किसी को नहीं पता।"),
    "l3": (ANCHOR, 18, 4, "क्योंकि ये है लॉकर! ना नाम, ना प्रोफ़ाइल, चौबीस घंटे में सब गायब।"),
    "s1": (ANCHOR, 20, 6, "बायो में लिंक खोलिए।"),
    "s2": (ANCHOR, 20, 6, "इंस्टॉल दबाइए।"),
    "s3": (ANCHOR, 20, 6, "अलाउ कीजिए।"),
    "s4": (ANCHOR, 20, 10, "बस, हो गया!"),
    "w1": (MAN, 20, 0, "बीटा सिर्फ़ ग्रेटर नोएडा में लाइव है।"),
    "w2": (MAN, 20, 0, "बाकी शहर? ऐप में वेटलिस्ट जॉइन कीजिए!"),
    "e1": (ANCHOR, 18, 6, "सीनियर या जूनियर को प्रपोज़ करना है? लॉकर पर नोट डालो!"),
    "e2": (ANCHOR, 15, 6, "लिंक बायो में है! डाउनलोड कीजिए!"),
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

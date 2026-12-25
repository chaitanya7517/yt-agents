import json,os
E=os.path.dirname(os.path.abspath(__file__))
S="राघव का सपने वाला रूप (वही राघव, वही चेहरा और कपड़े, पर शरीर हल्का पारदर्शी, सुनहरी-बैंगनी चमक के साथ)"
L=[ # img, text, prompt
('D01_HOOK','सपने में… अपनी ही मौत देखी है?',f'CLOSE-UP, चेहरा बहुत बड़ा: {S} फटी हुई हैरान आँखों से सीधे कैमरे को देख रहा है, उसके दोनों हाथों में लकड़ी के फ्रेम में उसकी अपनी मुस्कुराती फ़ोटो है जिस पर गेंदे की माला चढ़ी है (फ़ोटो का चेहरा साफ़ राघव का ही); पीछे रात का कमरा और एक दीया'),
('D02_SHH','डरिए मत… अग्नि पुराण, कुछ उल्टा ही कहता है।','EXTREME CLOSE-UP: असली राघव रात में बिस्तर पर बैठा, एक उँगली होंठों पर रखकर राज़ बताने वाली हल्की मुस्कान, आँखें सीधे कैमरे में; चेहरे पर सुनहरी और बैंगनी रोशनी'),
('D03_BOOK','उसमें सपनों का… पूरा एक अध्याय है।','राघव के हाथों में खुली हुई बहुत पुरानी बड़ी हस्तलिखित पोथी (पन्ने पर सिर्फ़ धुंधली सजावटी रेखाएँ, कोई अक्षर नहीं), पन्नों से सुनहरी रोशनी और छोटे-छोटे सपनों के चित्र (चाँद, हाथी, पहाड़) धुएँ जैसे उठ रहे हैं; राघव का हैरान चेहरा पास से'),
('D04_SHUBH','और अपनी मृत्यु देखना… वहाँ शुभ सपना बताया गया है।',f'राघव बिस्तर पर शांति से मुस्कुराते हुए सो रहा है, उसके ठीक ऊपर {S} हवा में तैर रहा है, अपने सोते शरीर को देखकर राहत और खुशी से मुस्कुरा रहा है; चारों ओर सुनहरी रोशनी और गिरती गेंदे की पंखुड़ियाँ; शांत, सुंदर, बिल्कुल डरावना नहीं'),
('D05_RONA','सपने में रोना… वो भी शुभ।',f'CLOSE-UP: {S}, गालों पर बहते बड़े आँसू जो नीचे गिरकर सुनहरे मोती और छोटे कमल बन रहे हैं; चेहरा भावुक, तारों भरा बैंगनी आसमान पीछे'),
('D06_SHAADI','पर सपने में… अपनी शादी?','राघव दूल्हे के रूप में (सुनहरी शेरवानी, लाल पगड़ी, सेहरा हटा हुआ, चेहरा पूरा दिखे), गले में वरमाला, बहुत खुश चौड़ी मुस्कान, कैमरे की ओर; पीछे फूलों का मंडप, रोशनियाँ, धुंधली बारात; चेहरा पास से'),
('D07_ASHUBH','वो… अशुभ सपनों में लिखी है!','वही दूल्हा राघव (सुनहरी शेरवानी, लाल पगड़ी, वरमाला), EXTREME CLOSE-UP, मुस्कान गायब, मुँह खुला, मज़ेदार चौंका हुआ चेहरा, एक भौंह ऊपर; पीछे मंडप की रोशनी बैंगनी-नीली हो रही है; हास्यपूर्ण, डरावना नहीं'),
('D08_SUBAH','और सूरज निकलते समय का सपना…',f'सूर्योदय: खिड़की से आती तेज़ सुनहरी धूप में राघव बिस्तर पर सो रहा है, उसके सिर के ऊपर सपने का चमकता बादल जिसमें सफ़ेद हाथी और फलों से लदा पेड़ है; खिड़की में उगता बड़ा नारंगी सूरज'),
('D08B_DAS','मान्यता है, दस दिन में फल देता है।','CLOSE-UP: राघव उगते सूरज वाली खिड़की के सामने दोनों हथेलियाँ खोलकर कैमरे को दसों उँगलियाँ दिखा रहा है (हर हाथ में ठीक पाँच उँगलियाँ), उत्साहित मुस्कान, सुनहरी धूप और उड़ती गेंदे की पंखुड़ियाँ'),
('D09_JAGO','बस एक बात… अच्छा सपना आए, तो दोबारा मत सोइए।','CLOSE-UP: राघव सुबह बिस्तर पर उठकर बैठा, बाल बिखरे, आँखें चमकती हुई, तकिया पीछे हटा रहा है, चेहरे पर ताज़ी मुस्कान; खिड़की से सुनहरी सुबह की रोशनी'),
('D10_MANYATA','ये पुरानी मान्यता है… भविष्यवाणी नहीं।','राघव सुबह की बालकनी में चाय का कप लिए, बगल में बंद पुरानी पोथी, हाथ से समझाने वाला इशारा, शांत भरोसे वाली मुस्कान, कैमरे की ओर; पास से, कमर से ऊपर'),
('D11_ASK','आपको आख़िरी सपना क्या आया था? कमेंट में लिखिए।',f'CLOSE-UP: राघव ठुड्डी पर हाथ रखे, उत्सुक मुस्कान, सीधे कैमरे को देख रहा है जैसे आपसे पूछ रहा हो; सिर के चारों ओर छोटे चमकते सपने (साँप, नदी, मंदिर, उड़ता पक्षी, चाँद) बैंगनी-सुनहरी धुंध में तैर रहे हैं; रात का आसमान'),
]
lines=[{"img":i,"text":t,"cuts":"auto"} for i,t,_ in L]
f=os.path.join(E,"short.json"); old=json.load(open(f,encoding="utf-8")) if os.path.exists(f) else {}
s={"look":"clean","loop":True,"cap_size":104,"cap_margin":620,"badge":"","end_text":"",
"top_text":"सपने में अपनी मौत?","top_to":3.2,"top_size":185,"top_margin":235,
"source":"Agni Purana 229 (Gangadharan) - research.md","lines":lines,"whoosh":"all","music":"none","detail_zoom":1.05,"push":0.035,
"voice_fx":"highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3000:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=2:attack=15:release=200:makeup=2"}
for k in("times_fixed","times_raw"):
    if k in old: s[k]=old[k]
json.dump(s,open(f,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
SUF=("राघव = is chat ki SABSE NAYI modern character sheet wala hi chehra (chhoti daadhi, olive shirt), har image mein bilkul wahi. Same style: cinematic 3D animated film look, warm painterly texture, bahut expressive chehra. "
"Rang: neela-baingani sapno wali raat aur sunehri chamak; jaadui, sundar, darawna KUCH NAHI. Kirdar bada, frame ka kam se kam aadha hissa bhare; oopari 15 pratishat hissa saada. Mukhya cheez beech ke 60 pratishat mein. "
"Image poore frame ko neeche tak bhare, koi kaali patti nahi. Vertical 9:16 portrait. Koi text, akshar, number ya watermark nahi.")
json.dump({"suffix":SUF,"images":[[i,p] for i,t,p in L]},open(os.path.join(E,"prompts.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
open(os.path.join(E,"script.md"),"w",encoding="utf-8").write("# d01 सपने में अपनी मौत देखना (सपनों का राज़ 1)\n\n"+"\n".join(t for i,t,p in L)+"\n")
print(len(" ".join(t for i,t,p in L).split()),"words")

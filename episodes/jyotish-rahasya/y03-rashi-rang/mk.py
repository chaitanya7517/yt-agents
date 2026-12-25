import json,os
E=os.path.dirname(os.path.abspath(__file__))
L=[ # img, text, push, trans, xf, prompt
('Y03_HOOK', 'अपनी राशि ढूँढिए… और नए साल के पहले दिन, इसी रंग का कुछ पहनिए।', 0.2, None, None, 'ek sundar sunehra raashi-chakra (12 raashi chinh, koi akshar nahi) aasman mein halka chamakta hua, neeche राघव muskurate hue upar dekh raha hai, subah ki roshni; kirdar frame ke NICHLE hisse mein'),
('Y03_WHY', 'हर राशि का एक स्वामी ग्रह है… और हर ग्रह का अपना रंग।', 0.12, 'wipe', 0.4, 'दादी ek purani panchang-pothi kholkar राघव ko dikha rahi hain, dono muskura rahe hain, beech mein diya, garam roshni (pothi par koi padhne layak akshar nahi)'),
('Y03_RED', 'मेष और वृश्चिक… स्वामी मंगल… लाल रंग।', 0.12, 'circle', 0.4, 'राघव haath mein ek chamakta laal gamchha lehrate hue muskura raha hai, laal gulab aur laal kumkum ki thaali, subah ki dhoop'),
('Y03_WHITE', 'वृषभ और तुला… स्वामी शुक्र… सफ़ेद और हल्का गुलाबी।', 0.12, 'wipe', 0.4, 'राघव haath mein ek safed aur halka gulabi gamchha liye, saamne safed phoolon ki maala aur gulabi kamal, komal ujli roshni'),
('Y03_GREEN', 'मिथुन और कन्या… स्वामी बुध… हरा रंग।', 0.12, 'circle', 0.4, 'राघव ek hara gamchha kandhe par daale tulsi aur hare paudhon ke beech muskura raha hai, subah ki dhoop'),
('Y03_MOON', 'कर्क… स्वामी चंद्रमा… सफ़ेद, चाँदी जैसा।', 0.12, 'wipe', 0.4, 'chaandni raat mein राघव ek chaandi jaisa chamakta safed gamchha liye chaand ki taraf dekh raha hai, komal neeli-safed roshni, khushnuma'),
('Y03_SUN', 'सिंह… स्वामी सूर्य… केसरिया और सुनहरा।', 0.12, 'circle', 0.4, 'ugte suraj ke saamne राघव ek kesariya-sunehra gamchha lehra raha hai, genda phool, sunehri roshni'),
('Y03_YELLOW', 'धनु और मीन… स्वामी गुरु… पीला रंग।', 0.12, 'wipe', 0.4, 'राघव peele phoolon aur haldi ki thaali ke saath ek chamakta peela gamchha liye muskura raha hai, kele ke patte, subah ki dhoop'),
('Y03_BLUE', 'मकर और कुंभ… स्वामी शनि… गहरा नीला।', 0.12, 'circle', 0.4, 'राघव ek gehra neela gamchha kandhe par daale shaant muskaan ke saath ek peepal ke ped ke paas diya rakh raha hai, shaam ki komal roshni, ujla mahaul'),
('Y03_TIP', 'ये ज्योतिष की परंपरा है… कपड़ा न हो, तो रुमाल या धागा भी चलेगा।', 0.12, 'wipe', 0.4, 'CLOSE-UP राघव ki kalai par ek rangeen dhaaga (kalava) baandhte hue दादी ke haath, garam diye ki roshni'),
('Y03_ASK', 'आपकी राशि क्या है? कमेंट में लिखिए।', 0.11, 'circle', 0.35, 'राघव aur दादी rang-birange dupatton ke dher ke saath baith kar has rahi hain, garam roshni'),
('Y03_END', 'Save कीजिए… और हर दोस्त को उसका रंग भेजिए।', 0.11, 'circle', 0.4, 'राघव aur दादी muskurate hue camera ki taraf dekh rahi hain, saamne jalta diya aur genda phool; kirdar frame ke NICHLE AADHE hisse mein, upar wala aadha khaali halka kesariya-sunehra aasman'),
]
lines=[]
for i,t,p,tr,xf,_ in L:
    d={"img":i,"text":t,"push":p}
    if xf: d["xf"]=xf
    if tr: d["trans"]=tr
    lines.append(d)
f=os.path.join(E,"short.json"); old=json.load(open(f,encoding="utf-8")) if os.path.exists(f) else {}
s={"look":"clean","cap_size":90,"cap_margin":540,"badge":"","end_text":"",
"top_text":"अपनी राशि का रंग","top_to":3.3,"top_size":96,"top_margin":340,
"source":"Rashi lords (standard Jyotish) + graha colours tradition (research.md)","lines":lines,"xfade":.45,
"whoosh":[n+1 for n,l in enumerate(L) if l[3]],"music":"none",
"voice_fx":"highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3000:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=2:attack=15:release=200:makeup=2"}
for k in("times_fixed","times","duration"):
    if k in old: s[k]=old[k]
json.dump(s,open(f,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
P={"suffix":"Kirdar is chat ki character sheet wale HI (same chehra, same kapde), same style: cinematic 3D animated film look, warm painterly texture. Rang: subah ki sunehri dhoop, kesariya, cream, haldi peela, genda phool, halka hara; khushnuma, shubh, ujla mahaul. Andhera ya daravna kuch nahi. Mukhya cheez frame ke beech ke 60 pratishat mein. Image poore frame ko neeche tak bhare, koi kaali patti nahi. Vertical 9:16 portrait. Koi text, akshar, number ya watermark nahi.",
"images":[[l[0],l[5]] for l in L]}
json.dump(P,open(os.path.join(E,"prompts.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
open(os.path.join(E,"script.md"),"w",encoding="utf-8").write("# y03 12 राशियों का शुभ रंग\n\n"+"\n".join(l[1] for l in L)+"\n")
print(len(" ".join(l[1] for l in L).split()),"words")

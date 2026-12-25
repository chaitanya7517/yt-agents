import json,os
E=os.path.dirname(os.path.abspath(__file__))
L=[ # img, text, push, trans, xf, prompt
('Y10_HOOK', 'क्या आप जानते हैं? 2027 शुक्रवार से शुरू हो रहा है… और शुक्रवार, लक्ष्मी जी का दिन है।', 0.2, None, None, 'Lakshmi ji ki ek sundar shaant murti kamal par, saamne jalta ghee ka diya, kamal ke phool, sunehri roshni ki halki chamak, ghar ka mandir; mukhya cheez frame ke NICHLE hisse mein, upar halka sunehra dhundhla background'),
('Y10_CLEAN', 'पहला काम… एक जनवरी की सुबह, घर और मुख्य द्वार साफ़ कीजिए।', 0.12, 'wipe', 0.4, 'subah subah राघव ghar ke mukhya darwaze ki deheri dho raha hai, haath mein pani ka lota, darwaze par genda phool ka toran, ugte suraj ki roshni'),
('Y10_RANGOLI', 'दूसरा… द्वार पर रंगोली, और घी का एक दीपक।', 0.12, 'circle', 0.4, 'राघव darwaze ke saamne kamal ki rangoli bana raha hai, beech mein ghee ka jalta diya, rang bikhre hue, subah ki sunehri dhoop'),
('Y10_BHOG', 'तीसरा… लक्ष्मी जी को खीर या कोई सफ़ेद मिठाई का भोग लगाइए।', 0.12, 'wipe', 0.4, 'ghar ke mandir mein दादी Lakshmi ji ki murti ke saamne chaandi ki katori mein kheer ka bhog rakh rahi hain, kamal ke phool, diya, shaant pavitra roshni'),
('Y10_DAAN', 'चौथा… किसी ज़रूरतमंद को मीठा खिलाइए। बाँटने से बरकत बढ़ती है।', 0.12, 'circle', 0.4, 'राघव ghar ke gate par muskurate hue ek chhoti bachchi aur uski maa ko mithai ka dibba de raha hai, sab khush, subah ki dhoop'),
('Y10_TULSI', 'पाँचवाँ… शाम को तुलसी के पास दीपक जलाइए, और एक मिनट धन्यवाद कहिए।', 0.12, 'wipe', 0.4, 'shaam ko aangan mein राघव tulsi ke paudhe ke paas diya jala raha hai, aankhen band, haath jode, aasman mein halki sunehri-gulabi shaam'),
('Y10_DONT', 'और मान्यता है… साल के पहले दिन झगड़ा और उधार, दोनों से बचिए।', 0.12, 'circle', 0.4, 'राघव aur दादी ghar mein ek doosre ko gale laga kar has rahi hain, peeche genda phool aur diye, khushnuma garam roshni'),
('Y10_ASK', 'आप एक जनवरी को सबसे पहले क्या करेंगे? कमेंट में लिखिए।', 0.11, 'wipe', 0.35, 'CLOSE-UP राघव muskurate hue sochta hua, haath mein ek chhota diya, peeche dhundhli rangoli aur toran, garam roshni'),
('Y10_END', 'Save कीजिए, अपनों को भेजिए… शुभ 2027।', 0.11, 'circle', 0.4, 'राघव aur दादी muskurate hue camera ki taraf dekh rahi hain, saamne kamal ki rangoli aur jalte diyon ki pankti; kirdar frame ke NICHLE AADHE hisse mein, upar wala aadha khaali halka kesariya-sunehra aasman'),
]
lines=[]
for i,t,p,tr,xf,_ in L:
    d={"img":i,"text":t,"push":p}
    if xf: d["xf"]=xf
    if tr: d["trans"]=tr
    lines.append(d)
f=os.path.join(E,"short.json"); old=json.load(open(f,encoding="utf-8")) if os.path.exists(f) else {}
s={"look":"clean","cap_size":90,"cap_margin":540,"badge":"","end_text":"",
"top_text":"2027 = शुक्रवार से शुरू","top_to":3.3,"top_size":96,"top_margin":340,
"source":"1 Jan 2027 = Friday; Friday = Lakshmi tradition (research.md)","lines":lines,"xfade":.45,
"whoosh":[n+1 for n,l in enumerate(L) if l[3]],"music":"none",
"voice_fx":"highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3000:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=2:attack=15:release=200:makeup=2"}
for k in("times_fixed","times","duration"):
    if k in old: s[k]=old[k]
json.dump(s,open(f,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
P={"suffix":"Kirdar is chat ki character sheet wale HI (same chehra, same kapde), same style: cinematic 3D animated film look, warm painterly texture. Rang: subah ki sunehri dhoop, kesariya, cream, haldi peela, genda phool, halka hara; khushnuma, shubh, ujla mahaul. Andhera ya daravna kuch nahi. Mukhya cheez frame ke beech ke 60 pratishat mein. Image poore frame ko neeche tak bhare, koi kaali patti nahi. Vertical 9:16 portrait. Koi text, akshar, number ya watermark nahi.",
"images":[[l[0],l[5]] for l in L]}
json.dump(P,open(os.path.join(E,"prompts.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
open(os.path.join(E,"script.md"),"w",encoding="utf-8").write("# y10 2027 शुक्रवार से शुरू - लक्ष्मी जी के दिन ये 5 काम\n\n"+"\n".join(l[1] for l in L)+"\n")
print(len(" ".join(l[1] for l in L).split()),"words")

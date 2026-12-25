import json,os
E=os.path.dirname(os.path.abspath(__file__))
L=[ # img, text, push, trans, xf, prompt
("Z01_HOOK","2027 किस ग्रह का साल है? जवाब इसी नंबर में छुपा है।",.2,None,None,"CLOSE-UP मीरा hairani aur khushi se upar dekh rahi hai, chehre par chaandi jaisi chamakti roshni; kirdar frame ke NICHLE hisse mein, upar ke 40 pratishat mein shaam ke gulabi-sunehre aasman mein ek bada chamakta poora chaand"),
("Z02_COUNT","दो, शून्य, दो, सात… जोड़िए तो ग्यारह। एक और एक… दो।",.12,"wipe",.35,"दादी muskurate hue apni ungliyon par ginti kar rahi hain, मीरा paas baith kar dhyaan se dekh rahi hai, aangan mein genda phool aur jalte diye"),
("Z03_CHANDRA","अंक ज्योतिष की मान्यता में… दो नंबर है चंद्र का। यानी चंद्रमा का साल।",.16,"circle",.4,"चंद्र देव: shaant, sundar yuva devta, gora chamakta chehra, safed-chaandi vastra, mukut par ardh chandra, haath aashirwad mein, safed kamal par khade, peeche bada sunehra-safed poora chaand, halka neela-gulabi ujla aasman, bhavya aur aadarpurn"),
("Z04_VEDA","ऋग्वेद कहता है… चंद्रमा, विराट पुरुष के मन से जन्मा।",.13,"wipe",.4,"sunehri roshni se bana ek vishaal shaant divya purush dhyaan mein, aankhen band, uske maathe aur hriday se ek chamakta poora chaand janm lekar upar uth raha hai, taaron bhara ujla neela-sunehra aasman"),
("Z05_THREE","ज्योतिष में चंद्र से जुड़े हैं… मन, माँ, और जल।",.12,"circle",.4,"shaant nadi kinare मीरा दादी ka haath pakde baithi hai, paani mein poore chaand ki chamakti parchhai, kinare par diye, garam sunehri shaam"),
("Z06_MIND","तो संकल्प भी तीन। पहला, मन… रोज़ दस मिनट, फ़ोन दूर रखकर शांत बैठिए।",.12,"wipe",.4,"मीरा subah ki sunehri dhoop mein aasan par aankhen band kiye shaanti se dhyaan mein baithi hai, paas ek chhoti mez par phone ulta rakha hua, khidki, tulsi ka paudha"),
("Z07_MOTHER","दूसरा, माँ… दिन में एक बार उनका हाल पूछिए।",.13,"circle",.4,"मीरा pyaar se दादी ko peeche se gale laga rahi hai, dono hans rahi hain, rasoi ke paas garam subah ki dhoop"),
("Z08_WATER","तीसरा, जल… पानी बचाइए, और किसी प्यासे को पिलाइए।",.12,"wipe",.35,"garam din mein मीरा mitti ke matke se ek thake hue buzurg raahgir ko peetal ke lote se paani pila rahi hai, buzurg ke chehre par muskaan, ped ki chhaon"),
("Z09_TWIST","और सुनिए… पंचांग का चैत्र वाला नया साल, सात अप्रैल को है।",.2,"fadewhite",.2,"vasant ki subah, ghar ke darwaze par aam ke patton ka toran, chhat par reshmi kapde aur kalash wali sundar gudi, rangoli, ugta sunehra sooraj, मीरा aur दादी haath jode muskura rahi hain"),
("Z10_CHANCE","यानी जनवरी का संकल्प टूटे… तो दूसरा मौका बाकी है।",.13,"circle",.4,"CLOSE-UP मीरा ke haathon mein bujhe hue diye ke paas ek naya diya jal raha hai, uske chehre par umeed bhari muskaan, garam sunehri roshni"),
("Z11_ASK","आपका पहला संकल्प कौन सा… मन, माँ, या जल? कमेंट कीजिए।",.11,"wipe",.35,"मीरा aur दादी jhoole par saath baith kar camera ki taraf utsukta se dekh rahi hain, shaam ki roshni, diye, genda phool"),
("Z12_END","इसे Save कीजिए… और अपनों को भेजिए।",.11,"circle",.4,"मीरा aur दादी muskurate hue haath jod kar camera ki taraf dekh rahi hain, saamne jalta diya; kirdar frame ke NICHLE AADHE hisse mein, upar wala aadha khaali halka kesariya aasman aur chhota poora chaand"),
]
lines=[]
for i,t,p,tr,xf,_ in L:
    d={"img":i,"text":t,"push":p}
    if xf: d["xf"]=xf
    if tr: d["trans"]=tr
    lines.append(d)
f=os.path.join(E,"short.json"); old=json.load(open(f,encoding="utf-8")) if os.path.exists(f) else {}
s={"look":"clean","cap_size":90,"cap_margin":540,"badge":"","end_text":"",
"source":"Numerology belief; Rigveda 10.90.13; Drik Panchang (research.md)","lines":lines,"xfade":.45,
"whoosh":[n+1 for n,l in enumerate(L) if l[3]],"music":"none",
"voice_fx":"highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3000:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=2:attack=15:release=200:makeup=2"}
for k in("times_fixed","times","duration"):
    if k in old: s[k]=old[k]
json.dump(s,open(f,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
P={"sheet":"Image banao: ek CHARACTER SHEET, 16:9, saaf halka cream-kesariya background, 2 kirdar khade, poora sharir, aage se, koi text ya naam nahi. Style: cinematic 3D animated film look (premium Indian family animation), warm painterly texture, soft golden light. 1) मीरा: 32 saal ki khushmizaaj Indian mahila, gehua rang, lambi choti, haldi-peeli aur maroon border wali suti saree, chhoti bindi, kaanch ki choodiyan, pyaari muskaan. 2) दादी: 70 saal ki pyaari dadi, safed baal joode mein, halki kesariya saree, chashma, maathe par chhoti bindi, mamta bhara chehra.",
"suffix":"Kirdar is chat ki character sheet wale HI (same chehra, same kapde), same style: cinematic 3D animated film look, warm painterly texture. Rang: subah ki sunehri dhoop, kesariya, cream, haldi peela, genda phool, halka hara; khushnuma, shubh, ujla mahaul. Andhera ya daravna kuch nahi. Mukhya cheez frame ke beech ke 60 pratishat mein. Image poore frame ko neeche tak bhare, koi kaali patti nahi. Vertical 9:16 portrait. Koi text, akshar, number ya watermark nahi.",
"images":[[l[0],l[5]] for l in L]}
json.dump(P,open(os.path.join(E,"prompts.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
open(os.path.join(E,"script.md"),"w",encoding="utf-8").write("# y02 2027 किस ग्रह का साल है?\n\n"+"\n".join(l[1] for l in L)+"\n")
print(len(" ".join(l[1] for l in L).split()),"words")

import json,os
E=os.path.dirname(os.path.abspath(__file__))
L=[ # img, text, push, trans, xf, prompt
("Y01_HOOK","साल ख़त्म होने से पहले… घर से ये 5 चीज़ें निकाल दीजिए।",.2,None,None,"मीरा ek chamakte saaf Indian ghar ke darwaze par muskurate hue ek khaali gatte ka dabba haath mein liye khadi hai, darwaze par genda phool ka toran, subah ki sunehri dhoop andar aa rahi hai; kirdar frame ke NICHLE hisse mein, upar ka 40 pratishat halka saaf garam aasman/deewar"),
("Y02_BELIEF","वास्तु की मान्यता है… पुरानी रुकी हुई चीज़ें, नए साल की बरकत रोकती हैं।",.12,"wipe",.4,"subah ki dhoop mein ek saaf sundar Indian living room, khidki se sunehri roshni ki kirnen, mandir ke kone mein jalta diya, sab kuch khula aur halka"),
("Y03_CLOCK","पहली… बंद घड़ी। रुका हुआ समय घर में मत रखिए… ठीक कराइए, या हटा दीजिए।",.13,"circle",.4,"CLOSE-UP deewar par ek purani lakdi ki ghadi jiski suiyan ruki hui hain, मीरा ka haath use pyaar se deewar se utaar raha hai, garam subah ki roshni"),
("Y04_GLASS","दूसरी… टूटा आईना या कांच। ध्यान से कागज़ में लपेटकर बाहर कीजिए।",.12,"wipe",.35,"मीरा dhyaan se ek tute hue chhote aaine ko purane akhbaar mein lapet rahi hai, haathon mein dastaane, saaf ujla kamra, koi khoon ya chot nahi"),
("Y05_PLANT","तीसरी… सूखे पौधे और मुरझाए फूल। उनकी जगह लगाइए, एक हरा पौधा… जैसे तुलसी।",.12,"circle",.4,"aangan mein मीरा ek sukhe murjhaye gamle ko hata kar ek hara bhara taaza tulsi ka paudha rakh rahi hai, muskaan, subah ki dhoop, rangoli"),
("Y06_IDOL","चौथी… टूटी मूर्ति या फटी तस्वीर भगवान की। फेंकिए नहीं… सम्मान से मंदिर या पीपल के पास रख आइए।",.12,"wipe",.4,"दादी shraddha se laal kapde mein lipti ek chhoti mitti ki murti dono haathon mein lekar ek chhote gaon ke mandir ke paas vishaal peepal ke ped ki taraf ja rahi hain, subah ki komal roshni, shaant pavitra mahaul"),
("Y07_DONATE","पाँचवीं… फटे जूते, पुराने कपड़े और कबाड़। जो पहनने लायक हो… उसका दान कीजिए।",.12,"circle",.4,"ghar ke gate par मीरा muskurate hue ek thaila tah kiye hue kapdon aur jooton ka ek gareeb parivaar ko de rahi hai, bachche khush, garam dopahar ki dhoop"),
("Y08_TWIST","और एक छठी चीज़… जो दिखती नहीं।",.2,"fadewhite",.2,"CLOSE-UP मीरा ruk kar sochti hui haath mein phone liye, phone ki screen par ek purani family photo (chehre dhundhle), garam diye ki roshni, halki nami aankhon mein"),
("Y09_CALL","किसी से पुरानी नाराज़गी। साल ख़त्म होने से पहले… बस एक फ़ोन कर लीजिए।",.13,"circle",.4,"मीरा phone kaan par lagaye khushi ke aansoon ke saath muskura rahi hai, khidki ke paas, shaam ki sunehri roshni"),
("Y10_ASK","आपके घर से सबसे पहले कौन सी चीज़ जाएगी? कमेंट में लिखिए।",.11,"wipe",.35,"shaam ko saaf chamakta ghar, darwaze par diye jal rahe hain, मीरा aur दादी saath baith kar muskura rahi hain, garam roshni"),
("Y11_END","इसे Save कीजिए… और अपनों को भेजिए।",.11,"circle",.4,"मीरा aur दादी muskurate hue camera ki taraf dekh rahi hain, saamne ek jalta diya aur genda phool; kirdar frame ke NICHLE AADHE hisse mein, upar wala aadha khaali halka kesariya-sunehra aasman"),
]
lines=[]
for i,t,p,tr,xf,_ in L:
    d={"img":i,"text":t,"push":p}
    if xf: d["xf"]=xf
    if tr: d["trans"]=tr
    lines.append(d)
f=os.path.join(E,"short.json"); old=json.load(open(f,encoding="utf-8")) if os.path.exists(f) else {}
s={"badge":"ज्योतिष रहस्य","hook_text":"ये 5 चीज़ें निकालें","hook_from":0,"hook_to_line":2,
"end_text":"{\\fs70\\c&H00E5FF&}वास्तु मान्यता\\N{\\fs60\\c&HFFFFFF&}Save • Share • Follow\\N{\\fs56\\c&HFFFFFF&}कल: 2027 किस ग्रह का साल?","end_from_line":len(L)-1,
"source":"Vastu folk beliefs (research.md)","lines":lines,"xfade":.45,
"whoosh":[n+1 for n,l in enumerate(L) if l[3]],"music":"none",
"voice_fx":"highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3000:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=2:attack=15:release=200:makeup=2"}
for k in("times_fixed","times","duration"):
    if k in old: s[k]=old[k]
json.dump(s,open(f,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
P={"sheet":"Image banao: ek CHARACTER SHEET, 16:9, saaf halka cream-kesariya background, 2 kirdar khade, poora sharir, aage se, koi text ya naam nahi. Style: cinematic 3D animated film look (premium Indian family animation), warm painterly texture, soft golden light. 1) मीरा: 32 saal ki khushmizaaj Indian mahila, gehua rang, lambi choti, haldi-peeli aur maroon border wali suti saree, chhoti bindi, kaanch ki choodiyan, pyaari muskaan. 2) दादी: 70 saal ki pyaari dadi, safed baal joode mein, halki kesariya saree, chashma, maathe par chhoti bindi, mamta bhara chehra.",
"suffix":"Kirdar is chat ki character sheet wale HI (same chehra, same kapde), same style: cinematic 3D animated film look, warm painterly texture. Rang: subah ki sunehri dhoop, kesariya, cream, haldi peela, genda phool, halka hara; khushnuma, shubh, ujla mahaul. Andhera ya daravna kuch nahi. Mukhya cheez frame ke beech ke 60 pratishat mein. Image poore frame ko neeche tak bhare, koi kaali patti nahi. Vertical 9:16 portrait. Koi text, akshar, number ya watermark nahi.",
"images":[[l[0],l[5]] for l in L]}
json.dump(P,open(os.path.join(E,"prompts.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
open(os.path.join(E,"script.md"),"w",encoding="utf-8").write("# y01 साल ख़त्म होने से पहले घर से ये 5 चीज़ें निकाल दें\n\n"+"\n".join(l[1] for l in L)+"\n")
print(len(" ".join(l[1] for l in L).split()),"words")

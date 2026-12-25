import json,os
E=os.path.dirname(os.path.abspath(__file__))
L=[ # img, text, push, trans, xf, prompt
('Y07_HOOK', '1 जनवरी 2027 को कोई नया काम शुरू करना है? ये समय नोट कर लीजिए।', 0.2, None, None, 'राघव ek diary aur pen liye muskurate hue kuch note kar raha hai, saamne ek chhota pital ka diya aur ek panchang-pothi, subah ki sunehri dhoop (koi padhne layak akshar nahi); kirdar frame ke NICHLE hisse mein'),
('Y07_BRAHMA', 'ब्रह्म मुहूर्त… सुबह 5:25 से 6:19 तक। संकल्प और पूजा के लिए।', 0.12, 'wipe', 0.4, 'bhor se pehle ka neela-sunehra aasman, राघव ghar ke mandir mein diya jala kar aankhen band karke baitha hai, shaant pavitra mahaul'),
('Y07_SUN', 'सूर्योदय… सुबह 7:14 पर। सूरज को जल चढ़ाइए।', 0.12, 'circle', 0.4, 'ugte suraj ke saamne chhat par राघव tambe ke lote se jal arpit kar raha hai, jal ki dhaar mein chamak, kesariya aasman'),
('Y07_RAHU', 'राहुकाल… 11:07 से 12:25 तक। मान्यता है, इसमें नया काम शुरू न करें।', 0.12, 'wipe', 0.4, 'दिन ki dhoop mein राघव ek naye dukaan ke darwaze par khadi ghadi ki taraf dekh kar intezaar kar raha hai, shaant muskaan (ghadi par koi number padhne layak nahi)'),
('Y07_ABHI', 'अभिजीत मुहूर्त… दोपहर 12:04 से 12:45 तक। यानी नया काम… 12:25 के बाद, और 12:45 से पहले।', 0.13, 'circle', 0.4, 'राघव muskurate hue apni nayi dukaan ke darwaze par nariyal phod raha hai, दादी aashirwad de rahi hain, genda phool, dopahar ki sunehri dhoop'),
('Y07_TITHI', 'उस दिन पौष कृष्ण नवमी है… और चित्रा नक्षत्र।', 0.12, 'wipe', 0.4, 'raat ke aasman mein ek chamakta sundar taara (Chitra) aur aadha chaand, neeche ek shaant gaon ka mandir, komal neeli-sunehri roshni'),
('Y07_CITY', 'ये समय दिल्ली का है… आपके शहर में कुछ मिनट आगे-पीछे हो सकता है।', 0.12, 'circle', 0.4, 'दादी ek purana panchang aur ek mobile phone dono haath mein liye muskura kar राघव ko samjha rahi hain, garam roshni (koi akshar nahi)'),
('Y07_END', 'Save कीजिए… 1 जनवरी को काम आएगा।', 0.11, 'circle', 0.4, 'राघव aur दादी muskurate hue camera ki taraf dekh rahi hain, saamne jalta diya aur genda phool; kirdar frame ke NICHLE AADHE hisse mein, upar wala aadha khaali halka kesariya-sunehra aasman'),
]
lines=[]
for i,t,p,tr,xf,_ in L:
    d={"img":i,"text":t,"push":p}
    if xf: d["xf"]=xf
    if tr: d["trans"]=tr
    lines.append(d)
f=os.path.join(E,"short.json"); old=json.load(open(f,encoding="utf-8")) if os.path.exists(f) else {}
s={"look":"clean","cap_size":90,"cap_margin":540,"badge":"","end_text":"",
"top_text":"1 जनवरी 2027 शुभ समय","top_to":3.3,"top_size":96,"top_margin":340,
"source":"Drik Panchang New Delhi, 1 Jan 2027 (research.md)","lines":lines,"xfade":.45,
"whoosh":[n+1 for n,l in enumerate(L) if l[3]],"music":"none",
"voice_fx":"highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3000:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=2:attack=15:release=200:makeup=2"}
for k in("times_fixed","times","duration"):
    if k in old: s[k]=old[k]
json.dump(s,open(f,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
P={"suffix":"Kirdar is chat ki character sheet wale HI (same chehra, same kapde), same style: cinematic 3D animated film look, warm painterly texture. Rang: subah ki sunehri dhoop, kesariya, cream, haldi peela, genda phool, halka hara; khushnuma, shubh, ujla mahaul. Andhera ya daravna kuch nahi. Mukhya cheez frame ke beech ke 60 pratishat mein. Image poore frame ko neeche tak bhare, koi kaali patti nahi. Vertical 9:16 portrait. Koi text, akshar, number ya watermark nahi.",
"images":[[l[0],l[5]] for l in L]}
json.dump(P,open(os.path.join(E,"prompts.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
open(os.path.join(E,"script.md"),"w",encoding="utf-8").write("# y07 1 जनवरी 2027 का शुभ समय\n\n"+"\n".join(l[1] for l in L)+"\n")
print(len(" ".join(l[1] for l in L).split()),"words")

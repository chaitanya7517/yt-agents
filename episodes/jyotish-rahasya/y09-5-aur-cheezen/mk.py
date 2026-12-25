import json,os
E=os.path.dirname(os.path.abspath(__file__))
L=[ # img, text, push, trans, xf, prompt
('Y09_HOOK', 'पिछली बार पाँच चीज़ें बताई थीं… आज पाँच और, जो नए साल से पहले घर से निकाल दीजिए।', 0.2, None, None, 'राघव muskurate hue ek bade saaf ghar ke kamre ke beech mein khada hai, haath mein ek khaali tokri, chaaron taraf subah ki sunehri dhoop, darwaze par genda phool ka toran; kirdar frame ke NICHLE hisse mein, upar halki saaf deewar'),
('Y09_CAL', 'पहली… पुराना कैलेंडर। बीता साल दीवार पर मत टाँगे रखिए… नया कैलेंडर लगाइए।', 0.13, 'wipe', 0.4, 'राघव deewar se ek purana kaagaz ka calendar utaar raha hai aur doosre haath mein ek naya chamakdaar calendar (koi akshar ya number padhne layak nahi, sirf rangeen chitra), subah ki dhoop'),
('Y09_POTS', 'दूसरी… टूटे और चटके बर्तन। इनसे हाथ भी कट सकता है… इन्हें बदल दीजिए।', 0.12, 'circle', 0.4, 'rasoi mein राघव dhyaan se ek chatke hue cheeni-mitti ke cup aur tuti plate ko alag tokri mein rakh raha hai, saaf chamakti rasoi, pital ke bartan, subah ki roshni'),
('Y09_LOCK', 'तीसरी… बंद पड़े ताले, जिनकी चाबी ही नहीं। मान्यता है, ये रुके हुए काम की निशानी हैं।', 0.12, 'wipe', 0.4, 'CLOSE-UP ek purani lakdi ki daraaz mein pade kuch zang lage bina chaabi ke taale, राघव ka haath unhe utha raha hai, garam roshni'),
('Y09_MED', 'चौथी… पुरानी, एक्सपायरी दवाइयाँ। ये सेहत के लिए ख़तरा हैं… आज ही छाँट दीजिए।', 0.12, 'circle', 0.4, 'राघव ek dawai ke dibbe se purani dawaiyon ke patte chhaant raha hai, paas mein दादी dekh kar sar hila rahi hain, saaf ujla kamra (dawaiyon par koi akshar nahi)'),
('Y09_PURSE', 'पाँचवीं… फटा पुराना पर्स। नए पर्स में, पहले दिन से, एक सिक्का रखिए।', 0.13, 'wipe', 0.4, 'CLOSE-UP राघव ke haath ek naye laal kapde ke batue mein ek chamakta sikka rakh rahe hain, paas mein ek purana phata batua, diye ki garam roshni, genda phool'),
('Y09_WHY', 'वास्तु की मान्यता है… जहाँ सफ़ाई, वहीं लक्ष्मी का वास।', 0.12, 'circle', 0.4, 'saaf chamakta ghar ka mukhya darwaza, deheri par rangoli aur Lakshmi ji ke charan-chinh, darwaze ke dono taraf jalte diye, subah ki sunehri roshni'),
('Y09_ASK', 'इनमें से कौन सी चीज़ आपके घर में है? कमेंट में लिखिए।', 0.11, 'wipe', 0.35, 'राघव aur दादी ghar ke saaf kamre mein baith kar has rahi hain, beech mein ek tokri jisme purani cheezen, garam shaam ki roshni'),
('Y09_END', 'Save कीजिए… और जिसका घर साफ़ होना है, उसे भेजिए।', 0.11, 'circle', 0.4, 'राघव aur दादी muskurate hue camera ki taraf dekh rahi hain, saamne jalta diya aur genda phool; kirdar frame ke NICHLE AADHE hisse mein, upar wala aadha khaali halka kesariya-sunehra aasman'),
]
lines=[]
for i,t,p,tr,xf,_ in L:
    d={"img":i,"text":t,"push":p}
    if xf: d["xf"]=xf
    if tr: d["trans"]=tr
    lines.append(d)
f=os.path.join(E,"short.json"); old=json.load(open(f,encoding="utf-8")) if os.path.exists(f) else {}
s={"look":"clean","cap_size":90,"cap_margin":540,"badge":"","end_text":"",
"top_text":"5 और चीज़ें निकालें","top_to":3.3,"top_size":96,"top_margin":340,
"source":"Vastu folk beliefs (research.md)","lines":lines,"xfade":.45,
"whoosh":[n+1 for n,l in enumerate(L) if l[3]],"music":"none",
"voice_fx":"highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3000:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=2:attack=15:release=200:makeup=2"}
for k in("times_fixed","times","duration"):
    if k in old: s[k]=old[k]
json.dump(s,open(f,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
P={"suffix":"Kirdar is chat ki character sheet wale HI (same chehra, same kapde), same style: cinematic 3D animated film look, warm painterly texture. Rang: subah ki sunehri dhoop, kesariya, cream, haldi peela, genda phool, halka hara; khushnuma, shubh, ujla mahaul. Andhera ya daravna kuch nahi. Mukhya cheez frame ke beech ke 60 pratishat mein. Image poore frame ko neeche tak bhare, koi kaali patti nahi. Vertical 9:16 portrait. Koi text, akshar, number ya watermark nahi.",
"images":[[l[0],l[5]] for l in L]}
json.dump(P,open(os.path.join(E,"prompts.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
open(os.path.join(E,"script.md"),"w",encoding="utf-8").write("# y09 नए साल से पहले घर से 5 और चीज़ें निकालें\n\n"+"\n".join(l[1] for l in L)+"\n")
print(len(" ".join(l[1] for l in L).split()),"words")

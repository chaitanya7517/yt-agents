import json,os
E=os.path.dirname(os.path.abspath(__file__))
L=[ # img, text, push, trans, xf, prompt
('Y05_HOOK', 'इस बार साल का आख़िरी दिन गुरुवार है… 31 दिसंबर की रात, ये 3 काम ज़रूर कीजिए, और 3 मत कीजिए।', 0.2, None, None, 'raat ko ek saaf sundar Indian ghar ka aangan, chhat par halki tim-timaati roshni ki ladiyan, aasman mein taare aur chaand, darwaze par diye; राघव muskurate hue aasman dekh raha hai, kirdar frame ke NICHLE hisse mein'),
('Y05_DIYA', 'पहला… सोने से पहले, मुख्य द्वार पर एक दीपक जलाइए।', 0.12, 'wipe', 0.4, 'raat ko राघव ghar ke mukhya darwaze ki deheri par ghee ka diya jala raha hai, diye ki garam sunehri roshni uske chehre par, genda phool ka toran'),
('Y05_THANKS', 'दूसरा… पूरे परिवार के साथ, बीते साल के लिए भगवान को धन्यवाद कहिए।', 0.12, 'circle', 0.4, 'ghar ke mandir ke saamne poora parivaar - राघव, दादी, ek aadmi aur do bachche - haath jode muskura rahe hain, diye ki roshni, shaant khushi'),
('Y05_NOTE', 'तीसरा… नए साल का एक संकल्प, काग़ज़ पर लिखकर मंदिर में रख दीजिए।', 0.12, 'wipe', 0.4, 'CLOSE-UP राघव ek chhote kaagaz ko moad kar ghar ke mandir mein bhagwan ke charnon ke paas rakh raha hai (kaagaz par koi padhne layak akshar nahi), diya, phool'),
('Y05_FIGHT', 'अब क्या न करें… पहला, साल का आख़िरी दिन झगड़े में मत बिताइए।', 0.13, 'fadewhite', 0.3, 'राघव aur दादी ek doosre ka haath pakad kar muskura rahi hain, maafi aur pyaar ka pal, garam diye ki roshni'),
('Y05_DISHES', 'दूसरा… मान्यता है, रात को झूठे बर्तन और कूड़ा घर में मत छोड़िए।', 0.12, 'circle', 0.4, 'raat ko saaf chamakti rasoi, राघव aakhiri bartan dho kar rakh raha hai, sab saaf, ek chhota diya khidki par'),
('Y05_DRIVE', 'तीसरा… पार्टी के बाद नशे में गाड़ी बिल्कुल मत चलाइए। घर पर कोई आपका इंतज़ार कर रहा है।', 0.13, 'wipe', 0.4, 'raat ko ghar ke darwaze par दादी aur ek chhota bachcha diya liye kisi ka intezaar karte hue muskura rahe hain, gali mein halki roshni, aasman mein taare'),
('Y05_ASK', 'आप 31 की रात क्या करने वाले हैं? कमेंट में लिखिए।', 0.11, 'circle', 0.35, 'CLOSE-UP राघव raat ko chhat par muskurate hue phone pakde, peeche halki roshni ki ladiyan aur taare'),
('Y05_END', 'Save कीजिए, अपनों को भेजिए।', 0.11, 'circle', 0.4, 'राघव aur दादी muskurate hue camera ki taraf dekh rahi hain, saamne jalta diya aur genda phool; kirdar frame ke NICHLE AADHE hisse mein, upar wala aadha khaali halka kesariya-sunehra aasman'),
]
lines=[]
for i,t,p,tr,xf,_ in L:
    d={"img":i,"text":t,"push":p}
    if xf: d["xf"]=xf
    if tr: d["trans"]=tr
    lines.append(d)
f=os.path.join(E,"short.json"); old=json.load(open(f,encoding="utf-8")) if os.path.exists(f) else {}
s={"look":"clean","cap_size":90,"cap_margin":540,"badge":"","end_text":"",
"top_text":"31 दिसंबर की रात","top_to":3.3,"top_size":96,"top_margin":340,
"source":"Folk customs + road safety (research.md)","lines":lines,"xfade":.45,
"whoosh":[n+1 for n,l in enumerate(L) if l[3]],"music":"none",
"voice_fx":"highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3000:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=2:attack=15:release=200:makeup=2"}
for k in("times_fixed","times","duration"):
    if k in old: s[k]=old[k]
json.dump(s,open(f,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
P={"suffix":"Kirdar is chat ki character sheet wale HI (same chehra, same kapde), same style: cinematic 3D animated film look, warm painterly texture. Rang: subah ki sunehri dhoop, kesariya, cream, haldi peela, genda phool, halka hara; khushnuma, shubh, ujla mahaul. Andhera ya daravna kuch nahi. Mukhya cheez frame ke beech ke 60 pratishat mein. Image poore frame ko neeche tak bhare, koi kaali patti nahi. Vertical 9:16 portrait. Koi text, akshar, number ya watermark nahi.",
"images":[[l[0],l[5]] for l in L]}
json.dump(P,open(os.path.join(E,"prompts.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
open(os.path.join(E,"script.md"),"w",encoding="utf-8").write("# y05 31 दिसंबर की रात 3 काम करें, 3 न करें\n\n"+"\n".join(l[1] for l in L)+"\n")
print(len(" ".join(l[1] for l in L).split()),"words")

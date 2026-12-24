import json,os
E=os.path.dirname(os.path.abspath(__file__))
L=[ # img, text, push, trans, xf, prompt
("C01_EYE","शनि ने बस एक बार देखा…",.22,None,None,"EXTREME CLOSE-UP शनि देव ki gehri neeli-kaali aankhen dheere upar uth rahi hain, aankhon mein halki neeli chamak, chehra frame ke NICHLE hisse mein, upar ka 40 pratishat shaant khaali gehra neela aasman"),
("C02_GONE","और गणेश जी का सिर, धड़ से अलग हो गया!",.2,"fadewhite",.2,"पार्वती ek sone ke palne ke paas hairani aur dukh se munh par haath rakhe, palne se ek tez sunehri roshni ki lakeer aasman ki taraf ud rahi hai, palne ke andar kuch dikh nahi raha, khoon ya ghaav nahi"),
("C03_BIRTH","ब्रह्मवैवर्त पुराण कहता है… गणेश जी के जन्म पर, सारे देवता आए।",.12,"wipe",.4,"kailash ka sunehra mahal, पार्वती muskurate hue godi mein ek nanhe bacche ko kapde mein lipte liye baithi hain (bacche ka chehra kapde ki ot mein), aas paas chamakte devta haath jode khushi se dekh rahe hain, phool barasti roshni"),
("C04_DOWN","पर शनि देव, नज़र नीचे किए खड़े रहे।",.11,None,.3,"wahi mahal, kone mein शनि देव akele khade, sir jhuka hua, aankhen zameen par, dono haath jode, baaki devta peeche dhundhle aur khush"),
("C05_CURSE","उन्हें श्राप था… वो जिसे देखेंगे, उसका सिर कट जाएगा।",.13,"wipe",.4,"CLOSE-UP शनि देव ka udaas chehra, aankhen band, unke peeche gehre neele dhuen mein ek chamakta neela shraap ka chakra, raat"),
("C06_INSIST","पर माँ पार्वती ने ज़िद की… मेरे बेटे को देखो!",.13,"circle",.4,"पार्वती pyaar aur zid se ek haath aage badhakar शनि देव ko palne ki taraf bula rahi hain, शनि देव hichkichate hue, sone ka palna beech mein"),
("C07_GLANCE","शनि ने आँख के कोने से… बस एक झलक देखी।",.14,None,.25,"EXTREME CLOSE-UP शनि देव ki ek aankh ka kona, putli tirchhi hokar side mein dekh rahi hai, neeli chamak, baaki chehra andhere mein"),
("C08_STRIKE","और बालक का सिर, उड़कर गोलोक चला गया।",.22,"fadewhite",.18,"raat ke aasman mein ek tez sunehri roshni ka gola badalon ke paar upar ek chamakte sunehre lok (golok) ki taraf ud raha hai, neeche kailash ka mahal chhota dikhta hai"),
("C09_GARUDA","तब विष्णु, गरुड़ पर उत्तर की ओर उड़े…",.12,"wipe",.4,"विष्णु गरुड़ ki peeth par baithe chaandni raat mein barfeele pahadon ke upar tezi se ud rahe hain, गरुड़ ke vishaal sunehre pankh faile hue, hawa mein baadal"),
("C10_ELEPHANT","और सोते हुए एक हाथी का सिर ले आए।",.12,"circle",.4,"chaandni raat, nadi kinare ek vishaal shaant safed-bhoora haathi uttar ki taraf sir karke gehri neend mein soya hai, paas mein विष्णु aur गरुड़ dheere utar rahe hain, sab shaant aur pavitra, koi hathiyar ya khoon nahi"),
("C11_GAJANAN","सिर जुड़ा… और बालक बने, गजानन!",.14,"circle",.4,"sone ke palne mein nanhe baal गणेश haathi ke chhote pyaare sir ke saath aankhen khol kar muskura rahe hain, chaaron taraf sunehri roshni ka ghera, पार्वती ki khushi ke aansu"),
("C12_TWIST","पर ग़ुस्से में पार्वती ने, शनि को भी श्राप दे दिया…",.2,"fadewhite",.2,"CLOSE-UP पार्वती ka chehra, aankhon mein gussa aur dukh, haath uthakar shraap de rahi hain, unke haath se laal-sunehri roshni, peeche andhera"),
("C13_LAME","इसी कथा के अनुसार, तभी से… शनि देव लंगड़ाकर चलते हैं।",.11,None,.3,"शनि देव ek pair se halka langdaate hue lambi andheri sadak par dheere chal rahe hain, peeche se chaand ki neeli roshni, unki lambi parchhai, udaas par shaant"),
("C14_HOME","जो शनिवार को शनि पूजा करते हैं… उन्हें ये कहानी भेजिए।",.11,"circle",.4,"aaj ka Indian ghar, shaniwar ki shaam: ek dadi aur pota peepal ke ped ke neeche sarson ke tel ka diya jala rahe hain, kirdar frame ke NICHLE AADHE hisse mein, upar wala aadha saada khaali gehra"),
("C15_FOLLOW","ऐसी और कहानियों के लिए… लाइक और फ़ॉलो कीजिए।",.11,"circle",.4,"baal गणेश (haathi ka chhota sir) muskurate hue aur शनि देव shaant muskaan ke saath ek saath camera ki taraf dekh rahe hain, saamne jalta diya; kirdar frame ke NICHLE AADHE hisse mein, upar wala aadha khaali gehra neela taaron wala aasman"),
]
lines=[]
for i,t,p,tr,xf,_ in L:
    d={"img":i,"text":t,"push":p}
    if xf: d["xf"]=xf
    if tr: d["trans"]=tr
    lines.append(d)
f=os.path.join(E,"short.json"); old=json.load(open(f,encoding="utf-8")) if os.path.exists(f) else {}
s={"badge":"ज्योतिष रहस्य","hook_text":"शनि की एक नज़र","hook_from":0,"hook_to_line":2,
"end_text":"{\\fs80\\c&H00E5FF&}ब्रह्मवैवर्त पुराण\\N{\\fs56\\c&HFFFFFF&}गणपति खंड\\N{\\fs60\\c&HFFFFFF&}अगली कहानी: व्रत में प्याज-लहसुन क्यों नहीं?","end_from_line":len(L)-2,
"source":"Brahma Vaivarta Purana, Ganapati Khanda, Shani Vikshana (research.md)","lines":lines,"xfade":.45,
"whoosh":[n+1 for n,l in enumerate(L) if l[3]],"music":"none",
"voice_fx":"highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3000:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=2:attack=15:release=200:makeup=2"}
for k in("times_fixed","times","duration"):
    if k in old: s[k]=old[k]
json.dump(s,open(f,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
P={"sheet":"Image banao: ek CHARACTER SHEET, 16:9, saaf gehra neela background, 5 kirdar khade, poora sharir, aage se, koi text ya naam nahi. Style: cinematic 3D animated film look (premium Indian mythology animation), painterly texture, dramatic rim light. 1) शनि देव: gehra neela-saanwla varn, shaant gambhir chehra, lohe aur neelam ka mukut, gehre neele vastra, gale mein neele ratn, koi hathiyar nahi. 2) पार्वती: sundar, laal-sunehri saree, sone ke gehne, maathe par bindi, mamta bhara chehra. 3) baal गणेश: nanha pyaara baccha, haathi ka chhota sir aur ek soond, peeli dhoti, sone ka chhota mukut. 4) विष्णु: neela varn, chaar haath, peeli dhoti, sone ka mukut, shankh aur chakra, shaant chehra. 5) गरुड़: insaani sharir, baaz jaisa chehra aur sunehri chonch, vishaal sunehre-laal pankh, sone ka mukut.",
"suffix":"Kirdar is chat ki character sheet wale HI (same chehra, same kapde), same style: cinematic 3D animated film look, painterly texture, gehra neela, sunehra aur halka laal rang, cinematic roshni. Devta poore samman ke saath, mazaak nahi. Mukhya cheez frame ke beech ke 60 pratishat mein. Image poore frame ko neeche tak bhare, koi kaali patti nahi. Khoon ya ghaav nahi. Vertical 9:16 portrait. Koi text, akshar, number ya watermark nahi.",
"images":[[l[0],l[5]] for l in L]}
json.dump(P,open(os.path.join(E,"prompts.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
open(os.path.join(E,"script.md"),"w",encoding="utf-8").write("# p02 शनि की एक नज़र… और गणेश जी का सिर\n\n"+"\n".join(l[1] for l in L)+"\n")
print(len(" ".join(l[1] for l in L).split()),"words")

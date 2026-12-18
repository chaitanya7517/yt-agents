import json,os
E=os.path.dirname(os.path.abspath(__file__))
L=[ # img, text, push, trans, xf, prompt
("C01_LAMP","वेद कहता है… समय से पहले, कोई नहीं मरता।",.2,None,None,"EXTREME CLOSE-UP गरुड़ ka chehra frame ke NICHLE hisse mein, badi sunehri aankhen hairani se seedhe camera ko dekh rahi hain, unke saamne ek chhota jalta diya, upar ka 40 pratishat shaant khaali neela aasman"),
("C02_WHY","तो फिर… कुछ लोग जल्दी क्यों चले जाते हैं?",.14,"fadewhite",.2,"shaam ka purana ghar, aangan mein ek khaali jhoola aur uske paas jalta diya, ek दादी darwaze se pyaar bhari yaad se jhoole ko dekh rahi hain, shaant, komal, sunehri roshni"),
("C03_ASK","यही सवाल गरुड़ ने… भगवान विष्णु से पूछा।",.13,"circle",.4,"गरुड़ ghutne ke bal haath jode विष्णु ki taraf dekh rahe hain, विष्णु shesh naag ke aasan par baithe, ksheer sagar, taaron bhari raat"),
("C04_VISHNU","विष्णु बोले… उम्र सौ साल की है, पर इंसान के कर्म, उसे घटा सकते हैं।",.11,None,.25,"CLOSE-UP विष्णु ka shaant karuna bhara chehra, haath ki hatheli ke upar ek chamakti sunehri jyoti jo dheere chhoti ho rahi hai, peeche taare"),
("C05_CHARAK","चरक संहिता साफ़ कहती है… हाँ, अकाल मृत्यु होती है।",.14,"wipe",.4,"चरक apne ashram mein diye ki roshni mein baithe, ek ungli uthakar gambhir par dayalu chehre se camera ko samjha rahe hain, aas paas jadi booti ke matke"),
("C06_CART","उदाहरण है, बैलगाड़ी का धुरा… जिस पर पहिया घूमता है।",.13,"circle",.4,"CLOSE-UP lakdi ki bailgaadi ka bada pahiya aur beech ka mazboot dhura, चरक ka haath dhure ko chhoo raha hai, sunehri roshni"),
("C07_ROAD","रास्ता अच्छा हो… तो वो अपनी पूरी उम्र चलता है।",.11,"wipe",.4,"subah ki sunehri roshni, seedhi saaf kacchi sadak par do safed bail aur bailgaadi aaram se chal rahi hai, kisaan muskura raha hai, hare khet"),
("C08_BREAK","पर बोझ ज़्यादा हो, या रास्ता ख़राब… तो वही धुरा, बीच में टूट जाता है।",.2,"fadewhite",.2,"bahut zyada boriyon se ladi bailgaadi gaddhon wali patthreeli sadak par jhuki hui, pahiye ka lakdi ka dhura beech se toot raha hai, lakdi ke tukde aur dhool udti hui, kisaan paas khada surakshit aur hairan, bail surakshit"),
("C09_SUDDEN","इंसान में यही है अकाल मृत्यु… हादसा, ज़हर, या बीमारी का ग़लत इलाज।",.13,"circle",.4,"ek jalta diya tez hawa mein kaanp raha hai, do haath use hawa se bachane ke liye gher rahe hain, gehra neela andhera, komal sunehri roshni, koi chehra nahi"),
("C10_TWIST","पर एक बात और… उम्र हमेशा से, सौ साल नहीं थी!",.18,"fadewhite",.2,"गरुड़ ka CLOSE-UP, hairani se aankhen badi, peeche aasman mein chaar chamakte vishaal sunehre chakra ek ke peeche ek"),
("C11_SATYA","मनुस्मृति की मान्यता है… सतयुग में उम्र थी, चार सौ साल।",.11,"wipe",.4,"satyug: sunehri duniya, oonche mazboot tejasvi purush aur mahila safed vastron mein, phoolon se bhare pedh, chamakti nadi, sab swasth aur khush"),
("C12_AGES","त्रेता में तीन सौ… द्वापर में दो सौ… और कलियुग में, सौ।",.11,None,.3,"chaar diye ek katar mein, pehla bahut bada aur tez jalta hua, doosra chhota, teesra aur chhota, chautha sabse chhota dheemi lau wala, gehra neela andhera, sunehri roshni"),
("C13_FOOD","चरक संहिता कहती है… ये शुरू हुआ, ज़्यादा खाने से!",.2,"fadewhite",.2,"mazedaar drishya: ek ameer गोल-मटोल purush (seth) laddu, poori aur mithai ke bade dher ke saamne, dono haath mein laddu, gaal phoole hue, aankhen chamakti, pracheen mahal"),
("C14_LAZY","ज़्यादा खाया… तो शरीर भारी, फिर थकान, फिर आलस।",.11,None,.25,"wahi seth pet par haath rakhe bade gaddi-takiye par let gaya, ubaasi leta hua, aas paas khaali thaliyan, mazedaar"),
("C15_GREED","आलस से जमा करना… और फिर, लालच।",.14,"circle",.4,"wahi seth anaaj ki boriyon aur sone ke sikkon ke dher ko dono baahon se gher kar pakde hue, aankhon mein laalach, peeche andhera"),
("C16_LIE","लालच से झूठ, ग़ुस्सा और डर आए… और उम्र, घटती गई।",.13,"wipe",.4,"do pracheen aadmi sikkon ki potli ke liye gusse se behas kar rahe hain, haath nahi uthaya, unke upar aasman mein sunehra chakra dhundhla pad raha hai, laal-neeli roshni"),
("C17_HOME","आपके घर में भी कोई कहता है… थोड़ा कम खाओ? ये वीडियो उसे भेजिए।",.11,"circle",.4,"aaj ka Indian ghar, raat ka khaana: दादी pyaar se pote ki thaali se ek laddu uthakar ungli dikha rahi hain, pota hans raha hai; kirdar frame ke NICHLE AADHE hisse mein, upar wala aadha saada khaali gehra"),
("C18_FOLLOW","ऐसी और कहानियों के लिए… लाइक और फ़ॉलो कीजिए।",.11,"circle",.4,"गरुड़ aur चरक ek saath muskurate hue camera ki taraf dekh rahe hain, saamne jalta diya; kirdar frame ke NICHLE AADHE hisse mein, upar wala aadha khaali gehra neela taaron wala aasman"),
]
lines=[]
for i,t,p,tr,xf,_ in L:
    d={"img":i,"text":t,"push":p}
    if xf: d["xf"]=xf
    if tr: d["trans"]=tr
    lines.append(d)
f=os.path.join(E,"short.json"); old=json.load(open(f,encoding="utf-8")) if os.path.exists(f) else {}
s={"badge":"ज्योतिष रहस्य","hook_text":"अकाल मृत्यु सच है?","hook_from":0,"hook_to_line":2,
"end_text":"{\\fs80\\c&H00E5FF&}गरुड़ पुराण {\\fs52\\c&HFFFFFF&}प्रेत. 24\\N{\\fs80\\c&H00E5FF&}चरक संहिता {\\fs52\\c&HFFFFFF&}वि. 3.24, 3.38\\N{\\fs80\\c&H00E5FF&}मनुस्मृति {\\fs52\\c&HFFFFFF&}1.83\\N{\\fs60\\c&HFFFFFF&}अगली कहानी: शनि की नज़र","end_from_line":len(L)-2,
"source":"Garuda Purana Preta Kalpa 24; Charaka Vimana 3.24, 3.38; Manusmriti 1.83 (research.md)","lines":lines,"xfade":.45,
"whoosh":[n+1 for n,l in enumerate(L) if l[3]],"music":"none",
"voice_fx":"highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3000:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=2:attack=15:release=200:makeup=2"}
for k in("times_fixed","times","duration"):
    if k in old: s[k]=old[k]
json.dump(s,open(f,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
P={"sheet":"Image banao: ek CHARACTER SHEET, 16:9, saaf gehra neela background, 5 kirdar khade, poora sharir, aage se, koi text ya naam nahi. Style: cinematic 3D animated film look (premium Indian mythology animation), painterly texture, dramatic rim light. 1) गरुड़: insaani sharir, baaz jaisa chehra aur sunehri chonch, badi sunehri aankhen, vishaal sunehre-laal pankh, sone ka mukut. 2) विष्णु: neela varn, chaar haath, peeli dhoti, sone ka mukut mor pankh ke bina, shankh aur chakra, shaant chehra. 3) चरक: boodhe pracheen vaidya rishi, safed lambi daadhi, safed baal jooda, kesariya dhoti, rudraksh, dayalu aankhen. 4) kisaan: 40 saal, safed pagdi, dhoti-kurta, muskurata. 5) दादी: 70 saal, safed baal, laal border wali cream saree, gol chashma.",
"suffix":"Kirdar is chat ki character sheet wale HI (same chehra, same kapde), same style: cinematic 3D animated film look, painterly texture, gehra neela, sunehra aur halka laal rang, cinematic roshni. Mukhya cheez frame ke beech ke 60 pratishat mein. Image poore frame ko neeche tak bhare, koi kaali patti nahi. Khoon ya ghaav nahi. Vertical 9:16 portrait. Koi text, akshar, number ya watermark nahi.",
"images":[[l[0],l[5]] for l in L]}
json.dump(P,open(os.path.join(E,"prompts.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
open(os.path.join(E,"script.md"),"w",encoding="utf-8").write("# q04 क्या अकाल मृत्यु सच में होती है?\n\n"+"\n".join(l[1] for l in L)+"\n")
print(len(" ".join(l[1] for l in L).split()),"words")

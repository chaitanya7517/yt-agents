import json,os
E=os.path.dirname(os.path.abspath(__file__))
L=[ # img, text, push, trans, xf, prompt
("Y04_HOOK","ये वीडियो ख़ुद को भेज दीजिए… और 2027 के लिए, ये चार बातें आज बोल दीजिए।",.2,None,None,"CLOSE-UP राघव muskurate hue apna phone dekh raha hai, phone ki screen se halki sunehri roshni uske chehre par, peeche dhundhle genda phool aur diye, raat ki garam roshni; kirdar frame ke NICHLE hisse mein, upar halka garam dhundhla background"),
("Y04_GITA","गीता कहती है… जिसकी जैसी श्रद्धा, वो वैसा ही बनता है।",.12,"wipe",.4,"दादी shaant muskaan ke saath ek khuli purani Bhagavad Gita (lal kapde par) haathon mein liye baithi hain, saamne jalta diya, subah ki komal sunehri roshni"),
("Y04_MONEY","पहली… मेरा पैसा रुकेगा नहीं। अटका हुआ पैसा लौटेगा… और नई कमाई आएगी।",.13,"circle",.4,"राघव khushi se ek chhote pital ke kalash mein sikke daal raha hai, kalash se halki sunehri chamak, saamne kuch sikke aur ek chhota laal bahi-khata, Lakshmi ji ke charan-chinh rangoli mein, garam shubh roshni"),
("Y04_WORK","दूसरी… मेरी मेहनत का पूरा फल मुझे मिलेगा। जहाँ हाथ लगाऊँ… वहाँ बरकत हो।",.12,"wipe",.4,"राघव apni chhoti saaf sundar silaai-kadhaai ki dukaan mein khada garv se muskura raha hai, grahak khush, dukaan mein rangeen kapde, subah ki dhoop andar aa raha hai"),
("Y04_HEALTH","तीसरी… मेरे घर में सेहत रहेगी, सुकून रहेगा… और अपनों का हाथ सिर पर रहेगा।",.12,"circle",.4,"ghar ke aangan mein दादी pyaar se राघव ke sir par aashirwad ka haath rakh rahi hain, राघव jhuka hua muskura raha hai, tulsi ka paudha, subah ki sunehri dhoop"),
("Y04_DREAM","चौथी… जो सपना सालों से दिल में है… वो इस साल पूरा होगा।",.13,"fadewhite",.3,"राघव chhat par khada aankhen band karke halki muskaan ke saath haath jod raha hai, saamne ugta suraj aur sunehre baadal, hawa mein halki chamakti roshni ke kan, aasha bhara mahaul"),
("Y04_ARGHYA","एक जनवरी की सुबह… सूरज को जल चढ़ाते हुए, ये चारों बातें तीन बार बोलिए।",.12,"wipe",.4,"subah ke ugte suraj ke saamne राघव tambe ke lote se jal ki dhaar arpit kar raha hai (surya arghya), jal ki dhaar mein suraj ki chamak, kesariya aasman, chhat par genda phool"),
("Y04_VEDA","यजुर्वेद की प्रार्थना है… तन्मे मनः शिवसंकल्पमस्तु… मेरा मन, शुभ संकल्प वाला हो।",.12,"circle",.4,"दादी aur राघव ghar ke mandir ke saamne aankhen band karke haath jode baithi hain, diye ki lau, dhoop ki patli lakeer, shaant pavitra mahaul"),
("Y04_TRUST","मन में डर नहीं, भरोसा रखिए… और मेहनत मत छोड़िए।",.12,"wipe",.35,"राघव aatmavishwas se muskurate hue ek ujli gali mein aage chal raha hai, haath mein thaila, peeche subah ki dhoop, log hello kar rahe hain"),
("Y04_CLAIM","अगर आप ये मानते हैं… तो कमेंट में लिखिए, स्वीकार है।",.11,"circle",.4,"CLOSE-UP राघव aur दादी ek saath phone ki taraf dekh kar has rahi hain, garam diye ki roshni, peeche genda phool ka toran"),
("Y04_END","इसे Save कीजिए, अपनों को भेजिए… 2027 आपका है।",.11,"circle",.4,"राघव aur दादी muskurate hue camera ki taraf dekh rahi hain, saamne jalte diyon ki ek pankti aur genda phool ki rangoli; kirdar frame ke NICHLE AADHE hisse mein, upar wala aadha khaali halka kesariya-sunehra aasman"),
]
lines=[]
for i,t,p,tr,xf,_ in L:
    d={"img":i,"text":t,"push":p}
    if xf: d["xf"]=xf
    if tr: d["trans"]=tr
    lines.append(d)
f=os.path.join(E,"short.json"); old=json.load(open(f,encoding="utf-8")) if os.path.exists(f) else {}
s={"look":"clean","cap_size":90,"cap_margin":540,"badge":"","end_text":"",
"top_text":"ये वीडियो ख़ुद को भेजें","top_to":3.3,"top_size":96,"top_margin":340,
"source":"Gita 17.3; Shukla Yajurveda 34.1-6 (research.md)","lines":lines,"xfade":.45,
"whoosh":[n+1 for n,l in enumerate(L) if l[3]],"music":"none",
"voice_fx":"highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3000:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=2:attack=15:release=200:makeup=2"}
for k in("times_fixed","times","duration"):
    if k in old: s[k]=old[k]
json.dump(s,open(f,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
P={"suffix":"Kirdar is chat ki character sheet wale HI (same chehra, same kapde), same style: cinematic 3D animated film look, warm painterly texture. Rang: subah ki sunehri dhoop, kesariya, cream, haldi peela, genda phool, halka hara; khushnuma, shubh, ujla mahaul. Andhera ya daravna kuch nahi. Mukhya cheez frame ke beech ke 60 pratishat mein. Image poore frame ko neeche tak bhare, koi kaali patti nahi. Vertical 9:16 portrait. Koi text, akshar, number ya watermark nahi.",
"images":[[l[0],l[5]] for l in L]}
json.dump(P,open(os.path.join(E,"prompts.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
open(os.path.join(E,"script.md"),"w",encoding="utf-8").write("# y04m (राघव) 2027 के लिए 4 संकल्प - ये वीडियो ख़ुद को भेजें\n\n"+"\n".join(l[1] for l in L)+"\n")
print(len(" ".join(l[1] for l in L).split()),"words")

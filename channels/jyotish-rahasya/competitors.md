# Jyotish Rahasya - competitor research (24 Dec 2026)

Method (same as untold-narak/competitors.md): YouTube Data API search, region IN, Hindi, sorted by views.
15 queries (ज्योतिष, राशिफल, राहु केतु, शनि देव, साढ़ेसाती, नज़र दोष, वास्तु शास्त्र, ज्योतिष उपाय, ग्रह नक्षत्र, कुंडली,
सपने में देखना, शुभ अशुभ संकेत, ग्रहण, मंगल दोष, शनिवार क्यों) x short/medium, plus 6 queries limited to videos since
1 Jun 2026 = 1,663 videos, 972 channels. Bhajans, aartis, mantras, TV serials (कुंडली भाग्य), film songs, vlogs filtered out.
Instagram numbers: Graph API business discovery with our own token (public business/creator accounts only).
Hooks: Hindi auto-captions of 13 top videos (yt-dlp).

## 1. The big finding: Shani Dev stories are the No. 1 story topic, and the 2026 winners are AI-animated kathas
| Views | Length | Posted | Channel (subs) | Title |
|---|---|---|---|---|
| 38.4M | 0:56 | 2023-06 | Bhakti Sangam (6.0M) | यशोदा माता ने पकड़ी शनिदेव की चोरी |
| 25.6M | 1:00 | 2023-08 | Jagan Sahu (1.1M) | जब हनुमान जी ने तोड़ा शनिदेव का घमंड |
| 14.4M | 1:38 | 2026-08 | Real Yash (0.59M) | रावण ने शनिदेव को सिंहासन के नीचे क्यों कैद किया? |
| 14.1M | 2:49 | 2025-04 | AnandPath (0.84M) | जब हनुमान जी की कुंडली में आया शनि ग्रह? (katha by a speaker) |
| 12.0M | 2:21 | 2026-06 | KaliYug (0.59M) | शनि तेरे चक्कर में मरते-मरते बचे महादेव! |
| 10.0M | 2:39 | 2026-10 | Atharv Animations (**40K subs**) | जब शनिदेव को बैठना पड़ा बाल हनुमान की पूँछ पर! |
| 9.3M | 2:55 | 2026-07 | My Divya Gyan (0.39M) | रावण ने शनिदेव को उल्टा क्यों लटकाया था? |
| 7.8M | 1:15 | 2025-08 | Sonatan Kahaniya (0.61M) | आख़िर क्यों सूर्यदेव अपने पुत्र शनि देव को सहन नहीं कर पाते थे |
| 7.6M | 1:07 | 2026-03 | Bhagwan Ka Parichay (3.5M) | छाया और शनिदेव की कहानी |
| 5.9M | 2:34 | 2026-11 | Maya Effects (0.38M) | One look from an orphan boy brought Shani down (पिप्पलाद) |
| 5.2M | 1:27 | 2026-10 | DivyaChronix (0.14M) | रावण ने शनिदेव को कैद क्यों किया था? |
| 4.0M | 2:46 | 2026-08 | Bol Kalia Bhakti (30K) | हनुमान जी की पूंछ पर बैठ गया शनि! |
| 3.3M | 3:00 | 2026-06 | Priyansh Shukla (2.8M) | शनिदेव को पत्नी ने क्यों दिया भयंकर श्राप? |
| 3.1M | 2:38 | 2026-07 | Jagadguru Hariprapanna (0.30M) | स्त्रियों पर शनि की दशा कभी नहीं पड़ती? |

Earlier research (16 Dec) adds: रावण-शनि 14M + 9M, शनि ने पिता पर दृष्टि क्यों डाली 0.9M, शिवलिंग पर दूध क्यों 6.5M.
- The same 6 plots come back again and again: **रावण ने शनि को कैद किया · हनुमान जी और शनि (तेल) · सूर्य-छाया-शनि ·
  शनि की दृष्टि से महादेव/गणेश · पत्नी का श्राप · पिप्पलाद**. Several of them are folk tales (not in Valmiki / the main
  Puranas): we tell them, but say "लोककथा" on screen.
- Small new channels win here: Atharv Animations 10M with 40K subs, Bol Kalia Bhakti 4M with 30K, DivyaChronix 5M with 140K.
- Our own p02 (शनि की नज़र और गणेश जी, ready 24 Dec) is already inside this proven group.

## 2. Other big topic groups (and whether they fit us)
| Group | Examples (views) | Fits us? |
|---|---|---|
| Dreams | सपने में सांप 15.7M, 10.8M, 9.4M, 8.2M; मरे हुए संबंधी सपने में 4.5M | Only as "पुरानी किताब क्या कहती है" (Agni Purana / Swapna adhyaya) + "ये मान्यता है, भविष्यवाणी नहीं". 10% max. |
| Body signs | आंख फड़कना 6.5M, 6.3M, 5.2M; तिल 4.0M, 3.8M; बिल्ली रास्ता काटे 4.1M; रात 3 बजे नींद 6.6M | Same rule: the origin story of the belief, not "your future". |
| Vastu tips | रबर प्लांट 16.6M, तवा उल्टा 12.4M, मुख्य द्वार 5.9M, कबाड़ 5.0M | Advice content, not stories. Not our promise; skip. |
| Paid/heavy upay | वशीकरण 10.4M, राहु का चमत्कारी उपाय 8.8M, गजकेसरी योग 16.3M | Against our rules (no remedies for sale, no promises). Skip. |
| Rashifal 2026 | कुंभ साढ़ेसाती 7.5M, 7.5M | Predictions. Skip. |
| Fear-sign talks | "घर की तरक्की रुक गई है? तुरंत देखो" 5.4M, **27,864 comments** (Pandit Mohit, ends with "call me") | Shows the comment pull of "हाँ या ना लिखो", but it sells fear. Skip the style, keep only the comment ask. |

## 3. Competitor channels
| Channel | YouTube subs | Instagram | Type |
|---|---|---|---|
| Astro Arun Pandit | 2.90M | **2.38M** (8.8K posts) | astrologer on camera, palmistry |
| Priyansh Shukla | 2.84M | 851K (348) | AI animated 2-3 min mythology |
| Happy Life Astro (Dr Yogesh Sharma) | 1.37M | 865K | astrologer, upay shorts |
| Vastu Tips | 5.90M | not found | "श्री कृष्ण कहते हैं" talks |
| Astro Tak | 4.58M | 55K | news-style astrology |
| Astro Trishla | 1.36M | not found | upay/vashikaran shorts |
| astrosync.in (owner's reference reel) | - | **96K from only 33 posts** | motion-graphics jyotish reels |
| Akshat Gupta (7C) | 1.39M | 84K | author, podcasts |
| Podtak30 | 0.61M | 53K | podcast clips with astrologers |
| Atharv Animations | 40K | 17K (197) | AI animated Shani/Hanuman kathas |
| Lex Sanatan | 70K | 8.5K | puja-vidhi shorts |
| Jai Madaan | 1.42M | **7.39M** (1.5K posts) | astrologer/vastu on camera |
| Maya Effects | 0.38M | **497K** (262 posts, "AI-generated profile") | AI mythology kathas (Shani-Pippalad 5.9M on YouTube) |
| DivyaChronix (@divyachronix1) | 0.14M | 26K (230) | AI Hindu mythology shorts |
| kalyugkedata_shanidevmaharaj | - | 6.5K (97) | Shani devotional page |
| Astro Trishla | 1.36M | no main account found (small fan pages only) | upay shorts |
| Real Yash, KaliYug, My Divya Gyan, Vastu Tips | 0.39-5.9M | not found on Instagram (searched 24 Dec) | YouTube only |
| **We** (@grahonkerahasya / @jyotish__rahasya) | 5 | 12 (5 posts) | |

Read: on Instagram the big jyotish pages are astrologers on camera (predictions/upay). **Animated graha stories on Instagram are
almost empty**: Priyansh Shukla and Maya Effects (general mythology, 850K / 497K) and small pages like DivyaChronix 26K and
Atharv 17K; no Shani/graha-only story page above 7K. astrosync.in shows that jyotish story reels can
reach ~96K followers with few posts.

## 4. Spoken hooks (auto-captions)
| Video | First words | Ending / CTA |
|---|---|---|
| Real Yash 14.4M, 1:38 | "रावण ने गुस्से में शनिदेव के पैर पर वार कर दिया… उन्हें अपने सिंहासन के नीचे उल्टा दबा दिया… आखिर एक राजा ने भगवान के साथ ऐसा क्यों किया?" | "नियति के आगे किसी की नहीं चलती। तो बोलिए जय हो शनिदेव।" |
| My Divya Gyan 9.3M, 2:55 | opens on dialogue: "शनि, आज तुम्हें मेरी आज्ञा माननी ही होगी…" / "रावण, मैं न्याय का देवता हूँ।" | Hanuman's promise + "जय श्री राम जय बजरंगबली" |
| Priyansh Shukla 3.3M, 3:00 | "एक समय ऐसा भी आया था जब शनिदेव की वक्र दृष्टि से स्वयं महादेव भी नहीं बच पाए…" then "लेकिन… ऐसे क्यों छिपना पड़ा?" | "सभी शिव भक्त कमेंट में जय शनिदेव" |
| Bhagwan Ka Parichay 7.6M, 1:07 | "आखिर सूर्यदेव के साथ इतना बड़ा धोखा कैसे हो गया?" | "भक्त कमेंट में जय शनिदेव अवश्य लिखें" |
| Sonatan Kahaniya 7.8M, 1:15 | starts in the drama: "जब सूर्य पुत्र शनि का जन्म हुआ तब सूर्यदेव ने क्रोधित होकर दंड दिया…" | "आगे क्या होगा देखने के लिए कमेंट करें। जय जय शनिदेव" (part series) |
| Jagan Sahu 25.6M, 1:00 | "एक दिन हनुमान जी नदी किनारे बैठ मज़े से केले खा रहे थे कि अचानक शनिदेव प्रकट हो गए…" (humour) | Shani asks forgiveness |
| AnandPath / Atharv 14M + 10M | the same speaker's katha (Atharv animated a sant's audio): "एक बार हनुमान जी की कुंडली में आ गया शनि…" | "राम भक्त पर कोई ग्रह नहीं आता" (comfort, not fear) |
| Pandit Mohit 5.4M | "अगर घर में यह एक चीज़ हो रही है तो समझ लेना… भयंकर नज़र लगी है… वरना बाद में पछताओगे" | "कमेंट में हाँ या ना लिखना… शेयर करना" (fear - we do not copy) |

Hook rules for us:
1. First 2 s = the shocking moment with two famous names, as action or dialogue ("रावण ने शनिदेव को सिंहासन के नीचे दबा दिया").
2. Then the "आखिर क्यों?" question by 4 s. Answer as a story with dialogue, one twist.
3. Ending = comfort, not fear: the lesson ("न्याय का देवता", "भक्त पर कृपा") + "कमेंट में जय शनिदेव लिखें" (every winner ends so).
4. Length of the 2026 winners: 1:27-3:00. Our own best (q04) was 55 s; people leave us at ~20 s, so 60-90 s first, longer only when watch % allows.

## 5. Covers
The 2026 hits use one premium AI picture (Shani in blue-black with crow and halo, Ravan's throne, Hanuman's tail coil),
gold/blue light, a short question in big Hindi letters, 😱 in the title. Same plan as Narak: premium picture + max 5-word
question + one highlighted word, same layout every reel, Shani's fixed look as the channel's face.

Study only: never copy their story lines, pictures or voices.

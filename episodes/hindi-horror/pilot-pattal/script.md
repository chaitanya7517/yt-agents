# Pilot: चौदहवीं पत्तल - cold open (target 70-85 s)
Ends before the photo is shown: the viewer sees only the chin and gamcha, the same as Bansi's. The reveal stays in the film's middle.

| # | Who | Line | Picture |
|---|---|---|---|
| 1 | narrator | तेरहवीं का खाना बनाने वाले को, मरने वाले का नाम किसी ने नहीं बताया। | covered photo, garland, diya |
| 2 | bansi | छोटू, पत्तल गिन। कितनी लगाईं? | two-shot at the fire -> Bansi |
| 3 | chhotu | तेरह, मामा। मालकिन ने तेरह ही बोला था। | Chhotu |
| 4 | narrator | आँगन में मेहमान बैठे थे। सिर झुकाए। किसी ने एक शब्द नहीं बोला। | row of guests -> one guest |
| 5 | chhotu | मामा… ये लोग साँस क्यों नहीं ले रहे? | Chhotu |
| 6 | bansi | चुप। अपना काम कर। | Bansi |
| 7 | narrator | खाना ख़त्म हुआ। बंसी जूठी पत्तलें उठाने लगा। ग्यारह… बारह… तेरह… | hands, leaf plates |
| 8 | narrator | फिर उसका हाथ रुक गया। | the fourteenth plate, haldi handprint |
| 9 | bansi | चौदह? | Bansi |
| 10 | thakurain | मैंने कहा था ना… चौदहवीं मत लगाना। | doorway -> thakurain |
| 11 | bansi | मैंने नहीं लगाई, मालकिन। क़सम से। | Bansi |
| 12 | thakurain | तो फिर… खाकर कौन गया? | thakurain |
| 13 | narrator | तभी हवा चली। और फ़ोटो से कपड़ा सरक गया। | cloth slips, chin + red gamcha |
| 14 | chhotu | मामा… ये तो… | Chhotu -> Bansi horrified -> title |

## How it was made (16 Dec 2026)
- Pictures: Gemini, one chat for everything. Each talking face = 4 drawings of the same frame (closed, half, open, blink), asked as "edit the LAST image, change ONLY this"; they came back aligned to the pixel.
- Voices (Gemini TTS, on trial until the owner agrees): narrator Enceladus, Bansi Orus, Chhotu Fenrir, thakurain Gacrux. A whispering Chhotu said "तेरा" for "तेरह", so line 3 uses chhotu1.wav (low voice, no whisper).
- Guests: never show a countable crowd; the story has exactly 13. The first wide picture had more than 25 people and was dropped (guests_row.png).
- Film: `python -m ytagents.film hindi-horror pilot-pattal` (shot list in film.json); about 3 minutes per 13 shots.
- Still weak: hands and guests do not really move, only camera, breath, light, smoke and cloth do.

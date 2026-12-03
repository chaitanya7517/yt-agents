# शुरू करें (लैपटॉप पर, एक बार)

1. ये इंस्टॉल करें: **Python 3.12**, **Git**, **ffmpeg**
   (PowerShell में: `winget install Python.Python.3.12`, `winget install Git.Git`, `winget install Gyan.FFmpeg`)
2. PowerShell खोलें और चलाएँ:
   ```
   cd $HOME
   git clone https://github.com/chaitanya7517/yt-agents
   cd yt-agents
   pip install -r requirements.txt
   ```
3. YouTube client जोड़ें (Downloads वाली client_secret फ़ाइल से अपने-आप):
   ```
   python -m ytagents import-client
   ```
4. चैनल से जोड़ें - ब्राउज़र खुलेगा, **sakshinalawade2026** चुनें, फिर चैनल **मिट्टी के किस्से** चुनें,
   "Google hasn't verified this app" आए तो **Advanced → Go to yt-agents → Continue/Allow**:
   ```
   python -m ytagents yt-login old-india
   python -m ytagents yt-check old-india
   ```
   आख़िरी कमांड चैनल का नाम दिखाए तो कनेक्शन तैयार है।

# पहला वीडियो पोस्ट करें (Episode 1)
```
python -m ytagents approve old-india ep01-village-1850 --by Sakshi
python -m ytagents publish old-india ep01-village-1850 --video "$HOME\Downloads\Ep1_Village_1850_FULL.mp4" --privacy private
```
पहले **private** डालें, YouTube Studio में देखें, सब ठीक हो तो Studio में Public करें
(या अगली बार `--privacy public`)।

Thumbnail: `episodes/old-india/ep01-village-1850/release/thumbnail.jpg` (A). B और C भी उसी फ़ोल्डर में हैं।
Custom thumbnail के लिए चैनल का फ़ोन वेरिफ़िकेशन ज़रूरी है: youtube.com/verify

**कभी भी** .env फ़ाइल, client_secret फ़ाइल या token किसी को न भेजें, चैट में भी नहीं।

# नया चैनल जोड़ना (अब एक ही कमांड)
YouTube पर चैनल बनाने के बाद (Claude ब्राउज़र में फ़ॉर्म भर देगा, आप बस "Create channel" दबाएँ):
```
python -m ytagents connect <channel-name>
```
ब्राउज़र में अकाउंट और चैनल चुनें, बस। बाकी सब (token, चैनल ID, जाँच) अपने-आप हो जाएगा।

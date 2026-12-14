# 🐱 Lesson Voices

**A friendly text-to-speech app for English teachers.**
Type or paste any text, choose a voice, an accent and a feeling, then listen and download the MP3.

- 🎙️ **50 free voices, no account needed:**
  - 20 offline voices (American and British) that run on your own computer, with no limits and no internet.
  - 30 online voices in **11 accents**: every **IELTS accent** (British, American, Australian, New Zealand, Canadian), plus Irish, South African, **Indian, Singaporean, Filipino and Hong Kong** English.
- ✨ **Voices with feelings:** cheerful, sad, excited, calm, serious, angry, whispering, storyteller… or describe your own ("like a tired teacher on Friday"). Add one or both **free** keys in the app's Settings page:
  - **Fish Audio:** no daily limit (fair use), plus a huge library of voices, including **Vietnamese-, Chinese-, Japanese- and Korean-accented English**.
  - **Google Gemini:** any voice in any accent, up to Google's free daily limit (the app uses several Google models to get you more).
- 🐱 **Cat mode:** turn any voice into a **Cat voice** or a tiny **Kitten voice**, or choose **Pure meow** to turn every word into a meow. The meows show the feeling: happy chirps, sad mews, angry hisses, calm purrs… It works with every voice, even the free ones, and needs no internet.
- 🐢 **Speed control** from very slow (great for beginners and dictation) to fast.
- 📚 **Library:** every speech is saved. Search by words, feeling, voice, accent or tag (like "Unit 5"), then replay, download or reuse the text.

---

## ⬇️ Get the app (once)

1. On this GitHub page, click the green **`<> Code`** button, then **Download ZIP**.
2. Find the ZIP in your **Downloads** folder and unzip it:
   - **Windows:** right-click it → **Extract All…** → **Extract**.
   - **Mac:** double-click it.
3. Move the unzipped folder somewhere easy to find, like **Documents**.

## ▶️ Start the app

### On Windows
Open the folder and double-click **`Start Lesson Voices (Windows)`**.

- If a blue box says **"Windows protected your PC"**, click **More info**, then **Run anyway**. (Windows shows this for any file from the internet.)

### On a Mac
Open the folder and double-click **`Start Lesson Voices (Mac)`**.

- If the Mac says it **"can't be opened"** or is **"from an unidentified developer"**: click **Done** (or OK), open  **System Settings → Privacy & Security**, scroll down and click **Open Anyway** next to "Start Lesson Voices (Mac)". Then double-click it again.
- On older Macs you can also right-click the file → **Open** → **Open**.

### What happens next
- A black window opens and shows some text. **Leave it open** while you use the app. Closing it stops the app.
- Your web browser opens **Lesson Voices** by itself. If it doesn't, open your browser and go to **http://localhost:8765**
- ⏳ **The first start takes a few minutes**, because the app downloads what it needs (about 300 MB in total). You'll see a progress bar. Later starts take a few seconds and work offline.

---

## ✨ Unlock feelings (optional, free, 2 minutes each)

The free voices always speak in a natural, neutral way. For feelings, click **⚙️ Settings** in the app and add one or both of these keys. The Settings page shows every step.

### 🐟 Fish Audio (recommended: no daily limit)
1. Click the **Fish Audio → API Keys** link, and sign up for free with Google or email.
2. Click **Create API key**, then **Copy**.
3. Paste it into the app and click **Check & save**.
4. **Find voices:** click a button like **Vietnamese** or **Indian**, listen to the samples, and click **＋ Add** on the ones you like. They appear on the Make audio page under that accent, with every feeling.

Fish Audio's voices are shared by its users, so quality varies. Listen first, then add the best ones.

### ✨ Google Gemini (any voice, any accent)
1. Click the **Google AI Studio** link and sign in with any Google (Gmail) account.
2. Click **Create API key**, then **Copy**. No credit card is needed.
3. Paste it into the app and click **Check & save**.

Google gives a free number of speeches with feelings every day. The app switches between Google's voice models to get you more. When they're all used up, the app tells you, and the other voices keep working.

**Will I ever pay?** No, unless you add billing to Google or buy credits on Fish Audio yourself. The app only uses the free options.

**Are my keys safe?** They're saved only on your computer (in the `data` folder) and never uploaded to GitHub. Never share your keys in an email or chat. If you pass the app to a friend, they should make their own keys.

---

## 🎧 IELTS tip

The IELTS Listening test mostly uses **British, Australian, New Zealand, American and Canadian** accents. You'll find them in the **IELTS accents** row. Make the same text in two or three accents, then play them to your class. It's a great way to train students' ears.

---

## 🧑‍🏫 How to use it

1. **Write your text**, or click an example to try it out.
2. **Choose a voice:** pick an accent (IELTS accents, more accents, or Asian accents) and, if you like, female or male. ⭐ marks our favourites.
3. **Choose a feeling.** The cat shows you the mood! Free voices use Neutral. Voices marked ✨ Tones can use every feeling, or you can type your own.
   Want something fun? Pick a **🐱 Cat mode** under the feelings.
4. **Choose a speed** and, if you like, add **tags** such as `Unit 5, listening`.
5. Press **🐾 Read it aloud!** The audio plays straight away. Click **⬇️ Download MP3** to save it for your slides, Google Classroom or WhatsApp.

Every voice has its own cat breed, and the cat's face changes with the feeling you pick. Choose your favourite mascot in **⚙️ Settings**.

Open **📚 My library** to find old speeches. Click a tag to filter, search for any word, and use **🔁 Use text again** to make a new version, for example slower or with another voice.

---

## 🆘 Problems?

| What you see | What to do |
|---|---|
| The black window closes straight away | Check your internet (the first start needs it), then double-click the start file again. |
| "Getting the free voices ready" stays stuck or shows an error | Check your internet and click **Try again**. |
| The browser says "This site can't be reached" | The black window must stay open. Start the app again, then go to http://localhost:8765 |
| "Google didn't accept your key" | Copy the key again from Google AI Studio and paste it on the Settings page. |
| "You've used all of today's free Google feelings" | Use a Fish Audio voice or a free voice, or try again tomorrow. |
| "Couldn't reach the online free voices" | Check your internet. The offline free voices (American and British) always work. |
| "Fish Audio didn't accept your key" | Copy the key again from Fish Audio and paste it on the Settings page. |
| Something else | Take a photo of the black window and send it to the person who shared the app with you. |

**Which computers work?** Windows 10 or 11, and Macs with macOS 14 (Sonoma) or newer (older Intel Macs: macOS 13 or newer). Linux users can run `./start-linux.sh`.

## 💾 Where are my speeches?

Everything you make is in the **`data`** folder inside the app folder: the library (`speeches.db`), the MP3s (`audio`) and your settings. To back up, copy the `data` folder. To move to a new version of the app, copy your `data` folder into the new app folder.

---

## 🛠️ For the curious: how it works

- **Python + Flask** run a small website on your own computer (it isn't on the internet).
- **[uv](https://docs.astral.sh/uv/)** is a helper that the start files install automatically. It downloads the right Python and everything else, so you don't need to install anything yourself.
- **[Kokoro](https://huggingface.co/hexgrad/Kokoro-82M)** (open source, Apache 2.0) makes the free offline voices.
- **[edge-tts](https://github.com/rany2/edge-tts)** reaches the free online voices built into the Microsoft Edge browser. It isn't an official service, so it may stop working one day.
- **[Fish Audio](https://docs.fish.audio)** (free `s3-pro-free` model) and **[Google Gemini TTS](https://ai.google.dev/gemini-api/docs/generate-content/speech-generation)** make the voices with feelings.
- **SQLite** stores your library in one file.
- The cats are drawn with code (`static/js/cats.js`): 16 breeds, including royal ones 👑, a Sphynx and a baby tiger. Choose your mascot in Settings. 🐾

```
tts-lesson-app/
├── Start Lesson Voices (Windows).bat   ← double-click to start (Windows)
├── Start Lesson Voices (Mac).command   ← double-click to start (Mac)
├── start-linux.sh                      ← start on Linux
├── app.py                 ← the website: pages and buttons
├── config.py              ← settings (folder names, port)
├── providers/             ← one file per voice service
│   ├── base.py            ← the rules every voice service follows + list of feelings
│   ├── kokoro_provider.py ← free offline voices
│   ├── edge_provider.py   ← free online voices, 11 accents
│   ├── fish_provider.py   ← Fish Audio: feelings + voice library
│   ├── gemini_provider.py ← Google voices with feelings
│   ├── demo_provider.py   ← beeping test voices
│   └── __init__.py        ← the list of services (add new ones here)
├── services/
│   ├── speech_service.py  ← makes audio and saves it
│   ├── search_service.py  ← finds, re-tags and deletes speeches
│   ├── settings_store.py  ← remembers your keys and Fish voices
│   └── audio.py           ← turns sound into MP3
├── database/              ← the library tables (SQLite)
├── templates/             ← the pages (HTML)
├── static/                ← look (CSS), cats and buttons (JavaScript), font
├── tests/                 ← automatic checks
└── data/                  ← YOUR speeches, audio and key (created on first start, never uploaded)
```

**Add another voice service** (for example ElevenLabs): create a file in `providers/` that follows `base.py`, and add it in `providers/__init__.py`. Nothing else needs to change.

**Run the automatic checks:** `uv run pytest`

The Nunito font is used under the SIL Open Font License (`static/fonts/OFL.txt`).

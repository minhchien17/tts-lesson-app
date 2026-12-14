# 🐱 Lesson Voices

**A friendly text-to-speech app for English teachers.**
Type or paste any text, choose a voice, an accent and a feeling, then listen and download the MP3.

- 🎙️ **20 free voices** (American and British, female and male). They run on your own computer: no account, no limits, and no internet needed after the first start.
- ✨ **Voices with feelings:** cheerful, sad, excited, calm, serious, angry, whispering, storyteller… or describe your own ("like a tired teacher on Friday"). Adds Australian accents too. Needs a **free** Google key, which you paste into the app in 2 minutes.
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

## ✨ Unlock feelings (optional, free, 2 minutes)

The free voices always speak in a natural, neutral way. For feelings and Australian accents:

1. In the app, click **⚙️ Settings**.
2. Click the **Google AI Studio** link and sign in with any Google (Gmail) account.
3. Click **Create API key**, then **Copy**. No credit card is needed.
4. Paste the key into the app and click **Check & save**. Done! 🎉

**Is it really free?** Google gives a free number of speeches with feelings every day. If you reach the limit, the app tells you, and the free voices keep working. It only costs money if you turn on billing in Google yourself (then about 3 US cents per minute of audio).

**Is my key safe?** It's saved only on your computer (in the `data` folder) and never uploaded to GitHub. Never share your key in an email or chat. If you pass the app to a friend, they should make their own key.

---

## 🧑‍🏫 How to use it

1. **Write your text**, or click an example to try it out.
2. **Choose a voice:** pick an accent (American, British, Australian) and, if you like, female or male. ⭐ marks our favourites.
3. **Choose a feeling.** The cat shows you the mood! Free voices use Neutral. Voices marked ✨ Tones can use every feeling, or you can type your own.
4. **Choose a speed** and, if you like, add **tags** such as `Unit 5, listening`.
5. Press **🐾 Read it aloud!** The audio plays straight away. Click **⬇️ Download MP3** to save it for your slides, Google Classroom or WhatsApp.

Open **📚 My library** to find old speeches. Click a tag to filter, search for any word, and use **🔁 Use text again** to make a new version, for example slower or with another voice.

---

## 🆘 Problems?

| What you see | What to do |
|---|---|
| The black window closes straight away | Check your internet (the first start needs it), then double-click the start file again. |
| "Getting the free voices ready" stays stuck or shows an error | Check your internet and click **Try again**. |
| The browser says "This site can't be reached" | The black window must stay open. Start the app again, then go to http://localhost:8765 |
| "Google didn't accept your key" | Copy the key again from Google AI Studio and paste it on the Settings page. |
| "You've used today's free Google tones" | Use a free voice for now, or try again tomorrow. |
| Something else | Take a photo of the black window and send it to the person who shared the app with you. |

**Which computers work?** Windows 10 or 11, and Macs with macOS 14 (Sonoma) or newer (older Intel Macs: macOS 13 or newer). Linux users can run `./start-linux.sh`.

## 💾 Where are my speeches?

Everything you make is in the **`data`** folder inside the app folder: the library (`speeches.db`), the MP3s (`audio`) and your settings. To back up, copy the `data` folder. To move to a new version of the app, copy your `data` folder into the new app folder.

---

## 🛠️ For the curious: how it works

- **Python + Flask** run a small website on your own computer (it isn't on the internet).
- **[uv](https://docs.astral.sh/uv/)** is a helper that the start files install automatically. It downloads the right Python and everything else, so you don't need to install anything yourself.
- **[Kokoro](https://huggingface.co/hexgrad/Kokoro-82M)** (open source, Apache 2.0) makes the free voices on your computer.
- **[Google Gemini TTS](https://ai.google.dev/gemini-api/docs/generate-content/speech-generation)** makes the voices with feelings.
- **SQLite** stores your library in one file. The cats are drawn with code. 🐾

```
tts-lesson-app/
├── Start Lesson Voices (Windows).bat   ← double-click to start (Windows)
├── Start Lesson Voices (Mac).command   ← double-click to start (Mac)
├── start-linux.sh                      ← start on Linux
├── app.py                 ← the website: pages and buttons
├── config.py              ← settings (folder names, port)
├── providers/             ← one file per voice service
│   ├── base.py            ← the rules every voice service follows + list of feelings
│   ├── kokoro_provider.py ← free voices on your computer
│   ├── gemini_provider.py ← Google voices with feelings
│   ├── demo_provider.py   ← beeping test voices
│   └── __init__.py        ← the list of services (add new ones here)
├── services/
│   ├── speech_service.py  ← makes audio and saves it
│   ├── search_service.py  ← finds, re-tags and deletes speeches
│   ├── settings_store.py  ← remembers your Google key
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

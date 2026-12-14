# 🎧 Lesson Voices

A small web app for English teachers. Type or paste text, choose a **male or female voice**, an **accent** (US, UK, Australian) and a **tone** (neutral, cheerful, serious, excited, calm, sad…), then listen and download the audio.

Every speech is saved, so you can find it again later by **words, tone, voice, accent or tag** (for example "Unit 5").

The app runs on your own computer. Your speeches and audio files stay on your computer too.

---

## What you need

- A computer with Windows, Mac or Linux
- About 20 minutes for the first setup
- A free Microsoft Azure account for the real voices (step 3). You can test the app without it first.

---

## Step 1: Install Python (one time only)

1. Go to <https://www.python.org/downloads/> and download the latest Python 3.
2. Run the installer.
   - **Windows:** on the first screen, tick **"Add python.exe to PATH"** before you click *Install Now*.
3. Check it worked. Open a terminal:
   - **Windows:** press the Start key, type `cmd`, press Enter.
   - **Mac:** press ⌘ + Space, type `Terminal`, press Enter.

   Type this and press Enter:
   ```
   python --version
   ```
   You should see something like `Python 3.13.1`. On a Mac, if that doesn't work, use `python3` instead of `python` in all the steps below.

## Step 2: Download the app and install its parts

1. On the GitHub page of this project, click the green **Code** button, then **Download ZIP**. Unzip it somewhere easy, such as your Documents folder.
2. In the terminal, go into the app folder. For example:
   ```
   cd Documents/tts-lesson-app
   ```
   Tip: type `cd ` (with a space) and then drag the folder into the terminal window.
3. Create a private "box" for the app's parts and install them:

   **Windows**
   ```
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```

   **Mac / Linux**
   ```
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
   You'll see `(.venv)` at the start of the line. That means the box is switched on.

## Step 3: Add your settings (the `.env` file)

1. In the app folder, make a copy of the file **`.env.example`** and name the copy **`.env`** (just a dot and "env", nothing after it).
   - **Windows:** in the terminal, type `copy .env.example .env`
   - **Mac / Linux:** type `cp .env.example .env`
2. **For a first test**, leave it as it is. `TTS_PROVIDER=demo` makes beeps instead of voices, so you can check that everything works.
3. **For real voices**, get a free Azure key:
   1. Go to <https://azure.microsoft.com/free/> and create a free account. Microsoft asks for a card to check who you are, but the free tier doesn't charge you.
   2. Open the Azure portal (<https://portal.azure.com>), search for **"Speech"** at the top and choose **Speech services**, then click **Create**.
   3. Fill in the form:
      - **Resource group:** click *Create new* and type any name, e.g. `lessons`
      - **Region:** one near you, e.g. *East US* or *Southeast Asia*
      - **Name:** any name, e.g. `my-lesson-voices`
      - **Pricing tier:** **Free F0** (500,000 characters free every month)
   4. Click **Review + create**, then **Create**. Wait a minute, then click **Go to resource**.
   5. Open **Keys and Endpoint**. Copy **KEY 1** and the **Location/Region** (for example `eastus`).
   6. Open your `.env` file with Notepad (Windows) or TextEdit (Mac) and change these lines:
      ```
      TTS_PROVIDER=azure
      AZURE_SPEECH_KEY=the-key-you-copied
      AZURE_SPEECH_REGION=eastus
      ```
   7. Save the file.

> 🔒 **Keep your key secret.** The `.env` file is listed in `.gitignore`, so it is never uploaded to GitHub. Never paste your key into any other file. If you share the app with a friend, they should make **their own** free key.

## Step 4: Start the app

In the terminal, with `(.venv)` showing, type:
```
python app.py
```
Then open your web browser and go to **<http://localhost:5000>**.

To stop the app, go back to the terminal and press **Ctrl + C**.

**Next time**, you only need to:
1. Open the terminal and `cd` into the app folder
2. Switch the box on: `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (Mac/Linux)
3. Run `python app.py`

---

## How to use it

### Make audio
1. Type or paste your text.
2. Choose **Voice** (female/male) and **Accent**. The **Speaker** list shows the voices that match, with how many tones each one has.
3. Choose a **Tone**. Only the tones that speaker can really do are shown.
4. Optional: move the **Speed** slider (slower is great for beginners), and add **tags** such as `Unit 5, listening`.
5. Click **▶ Make audio**. It plays straight away. Click **⬇ Download** to save the MP3.

### Find old speeches
Click **My speeches** at the top. Search by words, tag, tone, voice or accent. You can play, download, change tags or delete any speech.

### Good to know about tones
With Azure, **American voices have the most tones**. Some British voices have a few (for example cheerful or sad), and most Australian voices only have a neutral tone. The app always shows you which tones each voice has. A tip: choose an American voice when you need strong emotions.

---

## Problems?

| What you see | What to do |
|---|---|
| `python` is not recognised | Reinstall Python and tick **Add python.exe to PATH** (Windows), or use `python3` (Mac). |
| `No module named flask` | Switch the box on first (Step 4, "Next time", point 2), then run `pip install -r requirements.txt`. |
| "Azure refused the key" | Check the key and the region in `.env`. The region must be written like `eastus`, with no spaces. Restart the app after you change `.env`. |
| "Too many requests" | Wait a minute and try again. |
| The page doesn't open | Make sure the terminal still shows the app running, and use `http://localhost:5000`. |

---

## Where things are saved

- `data/speeches.db`: the database (text, voice, tone, date, tags)
- `data/audio/`: the audio files

The `data` folder isn't uploaded to GitHub. To back up your speeches, copy this folder somewhere safe.

---

## For the curious: how the code is organised

```
tts-lesson-app/
├── app.py                  ← starts the app and connects the pages
├── config.py               ← reads settings from .env
├── providers/              ← one file per voice service
│   ├── base.py             ← the rules every voice service follows
│   ├── azure_provider.py   ← Microsoft Azure
│   ├── demo_provider.py    ← beeps, for testing
│   └── __init__.py         ← list of services (add new ones here)
├── services/
│   ├── speech_service.py   ← makes audio and saves it
│   └── search_service.py   ← finds, re-tags and deletes speeches
├── database/
│   ├── schema.sql          ← the tables
│   └── db.py               ← talks to SQLite
├── templates/              ← the web pages (HTML)
├── static/                 ← style (CSS) and page behaviour (JavaScript)
└── tests/                  ← automatic checks
```

**To add another voice service** (for example Google or ElevenLabs), create a new file in `providers/` that follows `base.py`, add it in `providers/__init__.py`, and set `TTS_PROVIDER` in `.env`. Nothing else needs to change.

**To run the automatic checks:** `pip install pytest`, then `python -m pytest`.

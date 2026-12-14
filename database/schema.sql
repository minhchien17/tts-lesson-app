-- Every speech you make is saved here.
CREATE TABLE IF NOT EXISTS speeches (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    text        TEXT    NOT NULL,
    provider    TEXT    NOT NULL,   -- which voice service made it, e.g. "azure"
    voice_id    TEXT    NOT NULL,   -- e.g. "en-GB-SoniaNeural"
    voice_name  TEXT    NOT NULL,   -- e.g. "Sonia"
    gender      TEXT    NOT NULL,   -- "Female" or "Male"
    accent      TEXT    NOT NULL,   -- "en-US", "en-GB" or "en-AU"
    tone        TEXT    NOT NULL,   -- e.g. "cheerful"
    speed       REAL    NOT NULL DEFAULT 1.0,
    effect      TEXT    NOT NULL DEFAULT 'none',  -- cat voices: "cat", "kitten", "meow"
    audio_file  TEXT    NOT NULL,   -- file name inside data/audio/
    created_at  TEXT    NOT NULL    -- date and time, e.g. "2026-12-14 15:30:00"
);

-- Tags like "Unit 5" or "Listening test".
CREATE TABLE IF NOT EXISTS tags (
    id    INTEGER PRIMARY KEY AUTOINCREMENT,
    name  TEXT NOT NULL UNIQUE COLLATE NOCASE
);

-- Which speech has which tags (one speech can have many tags).
CREATE TABLE IF NOT EXISTS speech_tags (
    speech_id  INTEGER NOT NULL REFERENCES speeches(id) ON DELETE CASCADE,
    tag_id     INTEGER NOT NULL REFERENCES tags(id) ON DELETE CASCADE,
    PRIMARY KEY (speech_id, tag_id)
);

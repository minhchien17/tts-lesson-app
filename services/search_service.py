"""Finds, updates and deletes saved speeches."""

from database.db import clean_tags, connect, set_tags

BASE_QUERY = """
    SELECT s.*, GROUP_CONCAT(t.name, ', ') AS tags
    FROM speeches s
    LEFT JOIN speech_tags st ON st.speech_id = s.id
    LEFT JOIN tags t ON t.id = st.tag_id
"""


class SearchService:
    def __init__(self, config):
        self.config = config

    def search(self, words="", tone="", voice="", accent="", tag="", limit=300):
        conditions, params = [], []
        for word in (words or "").split():
            conditions.append("s.text LIKE ?")
            params.append(f"%{word}%")
        if tone:
            conditions.append("s.tone = ?")
            params.append(tone)
        if voice:  # e.g. "kokoro:bf_emma"
            conditions.append("s.provider || ':' || s.voice_id = ?")
            params.append(voice)
        if accent:
            conditions.append("s.accent = ?")
            params.append(accent)
        if tag:
            conditions.append(
                """s.id IN (SELECT st2.speech_id FROM speech_tags st2
                            JOIN tags t2 ON t2.id = st2.tag_id
                            WHERE t2.name = ? COLLATE NOCASE)"""
            )
            params.append(tag.strip())

        query = BASE_QUERY
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        query += " GROUP BY s.id ORDER BY s.created_at DESC, s.id DESC LIMIT ?"
        params.append(limit)

        with connect(self.config.DATABASE_PATH) as connection:
            return [dict(row) for row in connection.execute(query, params)]

    def get(self, speech_id):
        with connect(self.config.DATABASE_PATH) as connection:
            row = connection.execute(
                BASE_QUERY + " WHERE s.id = ? GROUP BY s.id", (speech_id,)
            ).fetchone()
        return dict(row) if row else None

    def filter_options(self):
        """Lists used to fill the search drop-downs."""
        with connect(self.config.DATABASE_PATH) as connection:
            tones = [r[0] for r in connection.execute(
                "SELECT DISTINCT tone FROM speeches ORDER BY tone")]
            voices = [dict(r) for r in connection.execute(
                """SELECT DISTINCT provider || ':' || voice_id AS voice_key, voice_name
                   FROM speeches ORDER BY voice_name""")]
            tags = [r[0] for r in connection.execute(
                "SELECT name FROM tags ORDER BY name COLLATE NOCASE")]
        return {"tones": tones, "voices": voices, "tags": tags}

    def update_tags(self, speech_id, raw_tags):
        with connect(self.config.DATABASE_PATH) as connection:
            set_tags(connection, speech_id, clean_tags(raw_tags))

    def delete(self, speech_id):
        speech = self.get(speech_id)
        if not speech:
            return False
        with connect(self.config.DATABASE_PATH) as connection:
            connection.execute("DELETE FROM speeches WHERE id = ?", (speech_id,))
            connection.execute(
                "DELETE FROM tags WHERE id NOT IN (SELECT tag_id FROM speech_tags)")
        audio_path = self.config.AUDIO_DIR / speech["audio_file"]
        if audio_path.exists():
            audio_path.unlink()
        return True

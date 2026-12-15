import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

import spreek


class MaakSpraakbestandTests(unittest.IsolatedAsyncioTestCase):
    @patch("spreek.edge_tts.Communicate")
    async def test_edge_tts_uses_selected_voice_and_audio_settings(
        self,
        communicate_factory: unittest.mock.MagicMock,
    ) -> None:
        communicate = communicate_factory.return_value
        communicate.save = AsyncMock()

        await spreek.maak_spraakbestand(
            "Hallo",
            Path("spraak.mp3"),
            "edge-tts",
            "nl-NL-FennaNeural",
            "+10%",
            "-2Hz",
            "+5%",
        )

        communicate_factory.assert_called_once_with(
            text="Hallo",
            voice="nl-NL-FennaNeural",
            rate="+10%",
            pitch="-2Hz",
            volume="+5%",
            max_retries=4,
            retry_delay=1.0,
        )
        communicate.save.assert_awaited_once_with("spraak.mp3")

    @patch("spreek.gTTS")
    async def test_gtts_uses_dutch_and_saves_mp3(
        self,
        gtts_factory: unittest.mock.MagicMock,
    ) -> None:
        await spreek.maak_spraakbestand(
            "Hallo",
            Path("spraak.mp3"),
            "gTTS",
            "nl-NL-FennaNeural",
            "+10%",
            "-2Hz",
            "+5%",
        )

        gtts_factory.assert_called_once_with(text="Hallo", lang="nl")
        gtts_factory.return_value.save.assert_called_once_with("spraak.mp3")

    async def test_unknown_engine_raises_value_error(self) -> None:
        with self.assertRaisesRegex(ValueError, "Onbekende spraakengine"):
            await spreek.maak_spraakbestand(
                "Hallo",
                Path("spraak.mp3"),
                "unknown",
                "nl-NL-ColetteNeural",
                "+0%",
                "+0Hz",
                "+0%",
            )


if __name__ == "__main__":
    unittest.main()

# infrastructure/audio/metadata_extractor.py
from dataclasses import dataclass
from mutagen import File
from mutagen.id3 import ID3
from mutagen.mp3 import MP3
from mutagen.flac import FLAC
from mutagen.oggvorbis import OggVorbis
import io
import base64


@dataclass
class AudioMetadata:
    title: str | None = None
    artist: str | None = None
    album: str | None = None
    duration: int | None = None  # seconds
    cover_image: bytes | None = None  # raw image bytes
    cover_mime: str | None = None  # image/jpeg or image/png


class AudioMetadataExtractor:
    def extract(self, file_bytes: bytes, filename: str) -> AudioMetadata:
        file_obj = io.BytesIO(file_bytes)
        audio = File(file_obj, easy=False)

        if audio is None:
            return AudioMetadata()

        metadata = AudioMetadata()

        # duration
        if hasattr(audio, "info") and hasattr(audio.info, "length"):
            metadata.duration = int(audio.info.length)

        # mp3 — ID3 tags
        if isinstance(audio, MP3):
            tags = audio.tags
            if tags:
                metadata.title = self._get_id3_text(tags, "TIT2")
                metadata.artist = self._get_id3_text(tags, "TPE1")
                metadata.album = self._get_id3_text(tags, "TALB")
                print(metadata)

                # cover image — APIC frame
                for key in tags.keys():
                    if key.startswith("APIC"):
                        apic = tags[key]
                        metadata.cover_image = apic.data
                        metadata.cover_mime = apic.mime
                        break

        # flac
        elif isinstance(audio, FLAC):
            metadata.title = self._get_vorbis(audio, "title")
            metadata.artist = self._get_vorbis(audio, "artist")
            metadata.album = self._get_vorbis(audio, "album")

            if audio.pictures:
                pic = audio.pictures[0]
                metadata.cover_image = pic.data
                metadata.cover_mime = pic.mime

        # ogg
        elif isinstance(audio, OggVorbis):
            metadata.title = self._get_vorbis(audio, "title")
            metadata.artist = self._get_vorbis(audio, "artist")
            metadata.album = self._get_vorbis(audio, "album")

        return metadata

    def _get_id3_text(self, tags, key: str) -> str | None:
        frame = tags.get(key)
        if frame and frame.text:
            return str(frame.text[0]).strip()
        return None

    def _get_vorbis(self, audio, key: str) -> str | None:
        values = audio.get(key)
        if values:
            return str(values[0]).strip()
        return None

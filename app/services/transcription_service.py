import io
import os
import tempfile
import logging
from faster_whisper import WhisperModel

logger = logging.getLogger(__name__)

class TranscriptionService:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(TranscriptionService, cls).__new__(cls, *args, **kwargs)
            cls._instance.model = None
        return cls._instance

    def get_model(self) -> WhisperModel:
        if self.model is None:
            logger.info("Initializing faster-whisper 'small' model on CPU (int8)...")
            # Load the model with CPU and int8 quantization for high-speed lightweight operation
            self.model = WhisperModel("small", device="cpu", compute_type="int8")
            logger.info("faster-whisper model successfully loaded.")
        return self.model

    async def transcribe_audio_bytes(self, audio_bytes: bytes) -> str:
        """
        Transcribes raw audio bytes (such as WAV or WebM/OGG) into text using faster-whisper.
        """
        if not audio_bytes:
            return ""

        # Write audio bytes to a temporary file
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
            temp_file.write(audio_bytes)
            temp_path = temp_file.name

        try:
            # Get the loaded model (lazy initialization)
            model = self.get_model()
            
            # Transcribe the audio file
            segments, info = model.transcribe(temp_path, beam_size=5)
            
            # Join transcription segments
            text_segments = [segment.text for segment in segments]
            full_text = " ".join(text_segments).strip()
            
            logger.info(f"Audio transcription completed. Language: {info.language} (conf: {info.language_probability:.2f})")
            return full_text
        except Exception as e:
            logger.error(f"Error during audio transcription: {e}", exc_info=True)
            raise e
        finally:
            # Ensure the temporary file is deleted
            if os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except Exception as cleanup_err:
                    logger.warning(f"Failed to clean up temporary file {temp_path}: {cleanup_err}")

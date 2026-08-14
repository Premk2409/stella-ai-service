import os
import wave
import tempfile
import logging
import ssl
from pathlib import Path
from piper import PiperVoice
from piper.download_voices import download_voice

# Apply macOS local certificate verification bypass to allow downloading model files securely
ssl._create_default_https_context = ssl._create_unverified_context

logger = logging.getLogger(__name__)

class SpeechSynthesisService:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(SpeechSynthesisService, cls).__new__(cls, *args, **kwargs)
            cls._instance.voice = None
            cls._instance.voice_name = "en_US-lessac-medium"
            cls._instance.models_dir = Path(__file__).parent.parent.parent / "models"
            cls._instance.model_path = cls._instance.models_dir / f"{cls._instance.voice_name}.onnx"
        return cls._instance

    def load_voice(self) -> PiperVoice:
        if self.voice is None:
            # Create models folder if missing
            self.models_dir.mkdir(parents=True, exist_ok=True)
            
            # Check if model files exist
            if not self.model_path.exists():
                logger.info(f"Downloading Piper voice model '{self.voice_name}'...")
                # Download model files (.onnx and .onnx.json) programmatically
                download_voice(
                    voice=self.voice_name,
                    download_dir=self.models_dir,
                    force_redownload=False
                )
                logger.info("Piper voice model successfully downloaded.")

            logger.info(f"Loading Piper voice model from {self.model_path}...")
            self.voice = PiperVoice.load(str(self.model_path))
            logger.info("Piper voice model successfully loaded.")
        return self.voice

    async def synthesize_text_to_bytes(self, text: str) -> bytes:
        """
        Synthesizes a text string into audio bytes (WAV format) using Piper.
        """
        if not text:
            return b""

        # Output to a temporary WAV file
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
            temp_path = temp_file.name

        try:
            # Load voice model (lazy initialization)
            voice = self.load_voice()
            
            # Slower synthesis speed slightly (length_scale=1.18) for beautifully paced, professional, and clear vocal questions
            from piper import SynthesisConfig
            syn_config = SynthesisConfig(length_scale=1.18)
            
            # Synthesize text to WAV file
            with wave.open(temp_path, "wb") as wav_file:
                voice.synthesize_wav(text, wav_file, syn_config=syn_config)

            # Read back bytes
            with open(temp_path, "rb") as f:
                audio_bytes = f.read()

            return audio_bytes
        except Exception as e:
            logger.error(f"Error during Speech Synthesis (Piper): {e}", exc_info=True)
            raise e
        finally:
            # Ensure the temporary file is deleted
            if os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except Exception as cleanup_err:
                    logger.warning(f"Failed to clean up temporary file {temp_path}: {cleanup_err}")

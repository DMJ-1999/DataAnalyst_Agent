"""Speech-to-text conversion with multiple ASR options."""

import io
import os
import sys
from typing import Optional

import requests

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

try:
    import speech_recognition as sr
    SPEECH_RECOGNITION_AVAILABLE = True
except ImportError:
    SPEECH_RECOGNITION_AVAILABLE = False

try:
    import dashscope
    from dashscope.audio.asr import Recognition as DashScopeASR
    DASHSCOPE_AVAILABLE = True
except ImportError:
    DASHSCOPE_AVAILABLE = False


class ASRClient:
    """Client for speech-to-text conversion with multiple backends."""

    def __init__(
        self,
        backend: str = "auto",
        api_key: Optional[str] = None,
    ):
        """Initialize ASR client.

        Args:
            backend: ASR backend ('whisper', 'google', 'sphinx', 'tingwu', 'auto')
            api_key: API key for the selected backend
        """
        self.backend = backend
        self.api_key = api_key
        self.max_file_size = 25 * 1024 * 1024  # 25 MB limit

        # Auto-select backend: prefer tingwu (Alibaba Cloud) for Chinese
        if backend == "auto":
            # Check for DashScope API key (Tongyi Tingwu)
            dashscope_key = os.getenv("DASHSCOPE_API_KEY")
            if dashscope_key:
                self.backend = "tingwu"
                self.api_key = dashscope_key
            elif OPENAI_AVAILABLE and api_key:
                self.backend = "whisper"
            elif SPEECH_RECOGNITION_AVAILABLE:
                self.backend = "google"
            else:
                raise ImportError(
                    "No ASR backend available. Install either:\n"
                    "  - openai: pip install openai\n"
                    "  - SpeechRecognition: pip install SpeechRecognition"
                )

        # Initialize backend
        if self.backend == "whisper":
            if not OPENAI_AVAILABLE:
                raise ImportError("OpenAI package not installed. Run: pip install openai")
            self.client = OpenAI(api_key=api_key)
        elif self.backend == "google":
            if not SPEECH_RECOGNITION_AVAILABLE:
                raise ImportError(
                    "SpeechRecognition package not installed. Run: pip install SpeechRecognition"
                )
            self.recognizer = sr.Recognizer()
        elif self.backend == "sphinx":
            if not SPEECH_RECOGNITION_AVAILABLE:
                raise ImportError(
                    "SpeechRecognition package not installed. Run: pip install SpeechRecognition"
                )
            self.recognizer = sr.Recognizer()
        elif self.backend == "tingwu":
            if not DASHSCOPE_AVAILABLE:
                raise ImportError(
                    "DashScope package not installed. Run: pip install dashscope"
                )
            if not self.api_key:
                raise ValueError(
                    "Tingwu backend requires an API key. "
                    "Set DASHSCOPE_API_KEY in your .env file."
                )
            # Initialize dashscope
            dashscope.api_key = self.api_key
        else:
            raise ValueError(f"Unknown backend: {self.backend}")

    def validate_audio(self, audio_bytes: bytes) -> bool:
        """Validate audio data before transcription.

        Args:
            audio_bytes: Raw audio bytes

        Returns:
            True if audio is valid, False otherwise
        """
        if not audio_bytes:
            return False

        if len(audio_bytes) > self.max_file_size:
            return False

        if len(audio_bytes) < 100:  # Too short to be meaningful
            return False

        return True

    def transcribe(self, audio_bytes: bytes, language: Optional[str] = None) -> str:
        """Transcribe audio to text.

        Args:
            audio_bytes: Raw audio bytes (WAV format recommended)
            language: ISO-639-1 language code (e.g., "zh" for Chinese, "en" for English)

        Returns:
            Transcribed text

        Raises:
            ValueError: If audio validation fails
            Exception: If transcription fails
        """
        if not self.validate_audio(audio_bytes):
            raise ValueError(
                "Invalid audio: must be between 100 bytes and 25 MB"
            )

        if self.backend == "whisper":
            return self._transcribe_whisper(audio_bytes, language)
        elif self.backend in ["google", "sphinx"]:
            return self._transcribe_sr(audio_bytes, language)
        elif self.backend == "tingwu":
            return self._transcribe_tingwu(audio_bytes)
        else:
            raise ValueError(f"Unknown backend: {self.backend}")

    def _transcribe_whisper(self, audio_bytes: bytes, language: Optional[str]) -> str:
        """Transcribe using OpenAI Whisper API."""
        audio_file = io.BytesIO(audio_bytes)
        audio_file.name = "audio.wav"

        kwargs = {
            "model": "whisper-1",
            "file": audio_file,
        }

        if language:
            kwargs["language"] = language

        try:
            response = self.client.audio.transcriptions.create(**kwargs)
            return response.text
        except Exception as e:
            raise Exception(f"Whisper transcription failed: {str(e)}")

    def _transcribe_tingwu(self, audio_bytes: bytes) -> str:
        """Transcribe using Alibaba Cloud Tongyi Tingwu (Paraformer).

        Uses DashScope SDK for Chinese speech recognition.
        """
        import tempfile
        import json
        import wave
        import audioop

        # Debug: check audio properties
        print(f"🎤 音频大小: {len(audio_bytes)} bytes", file=sys.stderr)

        # Parse WAV and convert to 16000Hz mono
        actual_rate = 16000
        try:
            with io.BytesIO(audio_bytes) as bio:
                with wave.open(bio, 'rb') as wf:
                    orig_rate = wf.getframerate()
                    channels = wf.getnchannels()
                    sampwidth = wf.getsampwidth()
                    frames = wf.getnframes()
                    duration = frames / orig_rate
                    print(f"🎤 原始音频: {orig_rate}Hz, {channels}声道, {sampwidth*8}bit, {duration:.2f}秒", file=sys.stderr)

                    # Read audio frames
                    audio_data = wf.readframes(frames)

            # Convert stereo to mono if needed
            if channels == 2:
                print("🎤 转换: 双声道 → 单声道", file=sys.stderr)
                audio_data = audioop.tomono(audio_data, sampwidth, 0.5, 0.5)

            # Resample to 16000Hz if needed
            if orig_rate != 16000:
                print(f"🎤 转换: {orig_rate}Hz → 16000Hz", file=sys.stderr)
                audio_data, _ = audioop.ratecv(audio_data, sampwidth, 1, orig_rate, 16000, None)

            # Create new WAV with 16000Hz mono
            with io.BytesIO() as out_bio:
                with wave.open(out_bio, 'wb') as out_wf:
                    out_wf.setnchannels(1)
                    out_wf.setsampwidth(sampwidth)
                    out_wf.setframerate(16000)
                    out_wf.writeframes(audio_data)
                converted_audio = out_bio.getvalue()

            print(f"🎤 转换后音频: 16000Hz, 单声道, {len(converted_audio)} bytes", file=sys.stderr)

        except Exception as e:
            print(f"🎤 音频转换失败，使用原始音频: {e}", file=sys.stderr)
            converted_audio = audio_bytes

        # Write audio bytes to a temporary file
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
            temp_file.write(converted_audio)
            temp_path = temp_file.name

        try:
            # Define callback for receiving results
            result_text = []

            def on_result(result):
                print(f"📞 回调结果: {result}", file=sys.stderr)
                if hasattr(result, "output") and hasattr(result.output, "text"):
                    result_text.append(result.output.text)
                elif isinstance(result, dict) and "output" in result:
                    output = result["output"]
                    if isinstance(output, dict) and "text" in output:
                        result_text.append(output["text"])

            # Create Recognition instance with 16000Hz sample rate
            recognition = DashScopeASR(
                model="paraformer-realtime-v2",
                format="wav",
                sample_rate=16000,
                callback=on_result,
            )

            # Call with file
            result = recognition.call(file=temp_path)

            print(f"通义听悟响应: {result}", file=sys.stderr)

            # Check result from callback or return value
            if result_text:
                return "".join(result_text)

            # Parse the result directly
            if hasattr(result, "output"):
                output = result.output
                if output is None:
                    raise Exception(
                        "语音识别返回空结果。可能原因：\n"
                        "1. 录音时间太短（请说话至少1-2秒）\n"
                        "2. 音量太小或静音\n"
                        "3. 麦克风未正确工作"
                    )
                # Check for 'sentence' field (list of sentences)
                if hasattr(output, "sentence"):
                    sentences = output.sentence
                    if isinstance(sentences, list):
                        texts = []
                        for s in sentences:
                            if isinstance(s, dict) and "text" in s:
                                texts.append(s["text"])
                            elif hasattr(s, "text"):
                                texts.append(s.text)
                        if texts:
                            return "".join(texts)
                if hasattr(output, "text"):
                    return output.text

            if isinstance(result, dict):
                if "output" in result:
                    output = result["output"]
                    if output is None:
                        raise Exception("语音识别返回空结果，请确保录音有声音且时长足够")
                    if isinstance(output, dict):
                        # Check for 'sentence' field
                        if "sentence" in output:
                            sentences = output["sentence"]
                            if isinstance(sentences, list):
                                texts = []
                                for s in sentences:
                                    if isinstance(s, dict) and "text" in s:
                                        texts.append(s["text"])
                                if texts:
                                    return "".join(texts)
                        if "text" in output:
                            return output["text"]

            raise Exception(f"无法解析语音识别结果: {result}")

        except Exception as e:
            error_msg = str(e)
            print(f"通义听悟错误: {error_msg}", file=sys.stderr)
            raise Exception(f"通义听悟语音识别失败: {error_msg}")
        finally:
            import os as os_module
            try:
                os_module.unlink(temp_path)
            except Exception:
                pass

    def _transcribe_sr(self, audio_bytes: bytes, language: Optional[str] = None) -> str:
        """Transcribe using SpeechRecognition library."""
        try:
            # Parse WAV header to get correct sample rate and width
            sample_rate, sample_width = self._parse_wav_header(audio_bytes)

            # Convert bytes to AudioData with correct parameters
            audio_data = sr.AudioData(audio_bytes, sample_rate, sample_width)

            if self.backend == "google":
                # Google Web Speech API (free, but has limits)
                lang = language if language else "zh-CN"
                text = self.recognizer.recognize_google(audio_data, language=lang)
                return text
            elif self.backend == "sphinx":
                # CMU Sphinx (offline, free, but lower accuracy)
                text = self.recognizer.recognize_sphinx(audio_data)
                return text
            else:
                raise ValueError(f"Unknown backend: {self.backend}")

        except sr.UnknownValueError:
            raise Exception(
                "语音识别失败：无法识别音频内容。请确保：\n"
                "1. 说话清晰，语速适中\n"
                "2. 周围环境安静，减少背景噪音\n"
                "3. 录音时间至少1秒\n"
                "4. 使用中文提问时，确保系统语言设置为中文"
            )
        except sr.RequestError as e:
            raise Exception(f"语音识别服务错误: {str(e)}")
        except Exception as e:
            raise Exception(f"语音识别失败: {str(e)}")

    @staticmethod
    def _parse_wav_header(audio_bytes: bytes) -> tuple:
        """Parse WAV file header to get sample rate and sample width.

        Returns:
            Tuple of (sample_rate, sample_width)
        """
        import struct
        try:
            if len(audio_bytes) < 44:
                return (16000, 2)  # Default fallback

            # Check RIFF header
            if audio_bytes[:4] != b'RIFF':
                return (16000, 2)  # Not a WAV file, use defaults

            # Parse fmt chunk
            # Sample rate at offset 24 (4 bytes)
            sample_rate = struct.unpack_from('<I', audio_bytes, 24)[0]
            # Bits per sample at offset 34 (2 bytes)
            bits_per_sample = struct.unpack_from('<H', audio_bytes, 34)[0]
            sample_width = bits_per_sample // 8

            return (sample_rate, sample_width)
        except Exception:
            return (16000, 2)  # Default fallback


def transcribe_audio(
    audio_bytes: bytes,
    api_key: Optional[str] = None,
    backend: str = "auto",
) -> str:
    """Convenience function to transcribe audio.

    Args:
        audio_bytes: Raw audio bytes
        api_key: API key (optional, for Whisper backend)
        backend: ASR backend ('whisper', 'google', 'sphinx', 'tingwu', 'auto')

    Returns:
        Transcribed text
    """
    client = ASRClient(backend=backend, api_key=api_key)
    return client.transcribe(audio_bytes)

# Sotto

**Private, on-device push-to-talk speech-to-text for macOS.**

*Sotto* (from *sotto voce*, "in a quiet voice") turns speech into text anywhere on your Mac. Hold **⌥ Option + Space**, speak, release. Sotto trims silence, transcribes locally with Whisper on Apple Silicon, pastes the text into whatever app has focus, and keeps every transcript in a searchable local vault. No audio ever leaves the machine.

## Architecture

```
 ⌥+Space (global hotkey)            ┌──────────────── Qt main thread ────────────────┐
 ┌─────────────────────────┐        │                                                │
 │ Hotkey process (pynput) │──mp.Queue──▶ DictationEngine (state: idle/recording/   │
 │ isolated from Qt runloop│        │        processing, Qt signals)                 │
 └─────────────────────────┘        │            │                     ▲             │
                                    │            ▼                     │             │
 Microphone ──▶ AudioRecorder ──────┼──▶ TranscriptionWorker (QThread) │             │
 (sounddevice, 16 kHz mono)         │      1. Silero VAD: speech check + trim        │
                                    │      2. Whisper large-v3-turbo on MLX          │
                                    │            │                                   │
                                    │            ▼                                   │
                                    │   TextInjector (clipboard + ⌘V)  ──▶ active app│
                                    │   DBManager (SQLAlchemy/SQLite) ──▶ Vault UI   │
                                    └────────────────────────────────────────────────┘
```

| Module | Role |
|---|---|
| `sotto/core/hotkey.py` | Global push-to-talk listener, run in a **separate process** so Qt's CFRunLoop on macOS cannot swallow the Carbon event taps pynput depends on |
| `sotto/core/recorder.py` | Thread-safe microphone capture into a float32 buffer |
| `sotto/core/vad.py` | Silero VAD speech detection and silence trimming (threshold, min speech/silence configurable) |
| `sotto/core/transcriber.py` | Lazy-loaded `mlx-whisper` inference, fed numpy arrays directly (no ffmpeg / temp files) |
| `sotto/core/engine.py` | State machine wiring capture → VAD → ASR → injection → storage via Qt signals |
| `sotto/core/injector.py` | Pastes into the focused app and restores the previous clipboard |
| `sotto/database/` | SQLite note store with star and soft-delete |
| `sotto/gui/` | Native PySide6 vault (three-pane), floating recording HUD, menu-bar tray |

## Design decisions

- **On-device inference.** Whisper large-v3-turbo runs through Apple's MLX framework on the unified-memory GPU, so dictation works offline and stays private.
- **VAD before ASR.** Clips with no detected speech are dropped before they reach Whisper, and leading/trailing silence is trimmed. This avoids Whisper's tendency to hallucinate text on silence and shortens the audio it has to decode.
- **Process isolation for input hooks.** Running the keyboard listener in-process with Qt silently broke global hotkeys on macOS. Moving it to its own process and bridging events through a `multiprocessing.Queue` fixed it.
- **Non-blocking pipeline.** Transcription runs on a `QThread`; results return to the UI thread through Qt signals.

## Running from source

Requires macOS on Apple Silicon and Python 3.11+.

```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python -m sotto.main
```

The first transcription downloads the Whisper model from Hugging Face (one time, a few GB). Grant **Microphone** and **Accessibility** permission when macOS asks; the global hotkey needs Accessibility.

## Building the macOS app

```bash
./scripts/build_macos_app.sh   # builds frontend, icon and dist/Sotto.app (arm64) via PyInstaller
```

## Configuration

Model, language, VAD thresholds, hotkey and injection mode live in `sotto/core/config.py`. Smaller models (`whisper-small`, `whisper-medium`) trade accuracy for speed and memory.

## Roadmap

- Evaluation harness: word error rate and end-to-end latency across Whisper model sizes, and VAD threshold ablations
- Context tagging by active application
- LLM-assisted formatting of transcripts
- Launch at login and first-run onboarding

Development notes are in [`docs/`](docs/).

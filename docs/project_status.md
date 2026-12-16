# Sotto: Project Status & Roadmap

**Date:** September 29, 2026  
**Status:** Rebranded, rebuilt, installed, and opened as Sotto with a J-only logo and matching macOS app icon.

---

## 🚀 Verified Project State

The codebase is now organized around a native macOS desktop app with a local transcription pipeline and a searchable vault. The project is no longer just a prototype; it is structured as a proper Python app with a GUI shell, database persistence, and a background dictation engine.

### ✅ Completed

#### 0) macOS app bundle runtime validation
- The original Apple Silicon app bundle at `dist/prototype .app` was successfully launched via direct terminal execution and completed a transcription pass.
- The renamed Apple Silicon bundle is built at `dist/Sotto.app`; bundle metadata, J icon, arm64 executable, and code signature were verified.
- The renamed app is installed at `~/Applications/Sotto.app`, opened via macOS Launch Services, and confirmed running.
- The original `~/Applications/prototype .app` remains as a fallback until the renamed app is confirmed in daily use.
- Runtime output showed the app start sequence, hotkey listener, VAD model load, Whisper model load, and a successful transcription pass.
- The built app transcribed real audio and completed the clipboard injection path inside the packaged runtime.
- This is the strongest evidence yet that the PyInstaller bundle is structurally correct and the app logic is working inside the frozen executable.

#### 1) Dictation engine
- Local transcription pipeline is in place through the core engine layer.
- The app records audio, runs VAD to discard silent chunks, and sends only meaningful audio to the Whisper model.
- The transcription flow is split into a background `QThread` so the UI remains responsive while the model processes audio.
- The hotkey system listens for a global push-to-talk trigger and can start/stop recording without leaving the active app.

#### 2) Database and note persistence
- SQLite is initialized under the user application support directory for macOS.
- Notes are saved with transcription text, duration, timestamp, and soft-delete metadata.
- The vault exposes a history view that can list, search, and display notes in a GUI.

#### 3) Desktop shell and web UI
- PySide6 provides the macOS desktop shell, system tray, floating recording HUD, and Qt WebEngine host window.
- The Vault is a React interface built with Vite, Framer Motion, and Lucide icons, using a light Montserrat theme and animated note transitions.
- Qt WebChannel connects the web UI to Python for note search, starring, deletion, clipboard copy, and recording controls.
- The production frontend is built to `frontend/dist` and loaded locally by Qt WebEngine; no browser service is needed at runtime.

#### 4) App bootstrap and runtime flow
- `sotto/main.py` initializes the app, database, engine, and window components in a single startup path.
- The app continues running quietly in the tray, with the vault window open on launch so the user sees the interface immediately.

---

## 📍 Current Reality

The project is in a strong working state. The installed bundle is branded Sotto throughout the UI, tray, and macOS app metadata, with a J-only mark and app icon. The app bundle is ad-hoc signed and the global hotkey still depends on macOS Accessibility permission.

The app can still be launched from source via:

```bash
cd frontend && npm ci && npm run build
cd ..
python -m sotto.main
```

And the bundled app was also validated with:

```bash
cd <project-root>
./dist/"Sotto.app"/Contents/MacOS/Sotto
```

The installed app can be opened from Terminal with:

```bash
open -a "$HOME/Applications/Sotto.app"
```

This means:
- the project is functionally implemented,
- the core dictation workflow is working in the frozen app as well as the source app,
- Accessibility trust is still required for global hotkeys on macOS,
- a final Finder/double-click launch pass is still the last user-facing packaging step.

---

## 🧩 Key Files in the Current Build

- `sotto/main.py` — application bootstrap and wiring
- `sotto/core/engine.py` — recording, transcription, injection, state handling
- `sotto/core/hotkey.py` — global hotkey listener
- `sotto/core/transcriber.py` — model-backed transcription implementation
- `sotto/core/vad.py` — silence trimming logic
- `sotto/core/injector.py` — paste-to-active-window behavior
- `sotto/database/db_manager.py` — note storage and retrieval
- `sotto/gui/` — Qt HUD/tray, WebChannel bridge, and WebEngine host
- `frontend/src/` — React interface and responsive styling
- `frontend/package.json` — frontend build dependencies and scripts
- `sotto.spec` — PyInstaller macOS app bundle definition
- `scripts/build_macos_app.sh` — repeatable frontend + `.app` build
- `scripts/create_app_icon.swift` — creates the J-only macOS app icon

---

## 🗺️ Roadmap to the Next Milestone

### Phase 4: Packaging and Distribution
This is the immediate next milestone and the main step between a working app and a final product.

- [x] Add an arm64 PyInstaller bundle definition and reproducible build script.
- [x] Build `dist/Sotto.app` with PyInstaller for arm64.
- [x] Add the J-only icon and Sotto display/bundle identity.
- [x] Verify app metadata, frontend resources, icon, and code signature.
- [x] Install and open `~/Applications/Sotto.app`.
- [x] Validate direct launch and runtime resources in the original bundle.
- [x] Confirm Qt WebEngine, MLX, VAD, microphone and accessibility behavior in the bundle via direct runtime smoke test.
- [x] Install the original app in the user's `~/Applications` folder and open it through Launch Services.
- [ ] Move the app to the system `/Applications` folder if desired; this may prompt for administrator permission.
- [ ] Add launch-at-login behavior for a smoother daily workflow.

### Phase 5: Product Polish
Once packaging is stable, the project can move into a deeper "second brain" phase.

- [ ] Context tagging by active application
- [ ] AI-assisted formatting of transcribed notes
- [ ] Optional export or backup flows for the local vault
- [ ] Better onboarding and first-run UX for model download/setup

---

## ⚠️ Known Gaps

1. The app now starts correctly in the project ARM64 venv, but the global hotkey still needs macOS Accessibility permission before `⌥ Option + Space` will work reliably.
2. Auto-start at login has not yet been implemented.
3. First-run dependency setup and model loading should be smoother for non-technical users.
4. The app still needs a final polished app icon and branding pass for a production-ready desktop experience.
5. The direct terminal launch was valid again after the runtime fix, and a final user double-click launch from Finder should still be tested once the macOS permission prompt is accepted.

## 🔧 Runtime Fixes Applied

- Replaced the undefined `AudioLines` icon in the React vault UI with the already-imported `Mic2` icon to remove the JavaScript crash that prevented the vault screen from rendering.
- Repaired the stale x86_64 NumPy install in the local project venv by reinstalling the ARM64 wheel so the app now imports correctly on Apple Silicon.
- Verified the app starts in the project environment again with:

```bash
cd <project-root>
./venv/bin/python -m sotto.main
```

The app boots and logs the expected start-up message, with only the expected macOS Accessibility warning remaining until permission is granted.

---

## ✅ Recommended Next Step

The next practical milestone is user-facing launch verification, not another major feature expansion. Grant Accessibility permission to the Sotto copy in `~/Applications`, then verify its global hotkey from the actual macOS desktop environment. The old prototype build can be removed after the renamed app has been confirmed in daily use.

Once that is complete, the roadmap can move cleanly into polish, AI formatting, and deeper note intelligence.

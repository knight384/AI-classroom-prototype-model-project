# Voice and audio guide

## Run a local synthetic classroom

Use the test-only auth and education fixtures below to verify the real Windows microphone and speaker without contacting an identity or classroom AI provider. Use a fresh local data directory and synthetic questions. The browser speech APIs remain unmodified in this manual run. Keep both services on loopback.

From the repository root, start a PowerShell terminal for the API and its single graph worker.

```powershell
$env:BROWSER_INTEGRATION_DIR = Join-Path $env:TEMP ("classroom-voice-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $env:BROWSER_INTEGRATION_DIR
$env:BROWSER_API_PORT = '8358'
$env:PYTHONPATH = 'tests'
Set-Location apps/api
uv sync --locked
uv run --locked python -m browser_server
```

Note the directory printed by PowerShell. In a second PowerShell terminal from the repository root, use the exact same directory.

```powershell
$env:BROWSER_INTEGRATION_DIR = '<path printed by the API terminal>'
$env:BROWSER_API_PORT = '8358'
$env:AUTH_APP_ORIGIN = 'http://127.0.0.1:3358'
$env:APP_ENV = 'development'
$env:AUTH_ENABLE_TEST_SIGNUPS = 'true'
$env:NEXT_PUBLIC_SUPABASE_URL = 'https://auth.classroom.invalid'
$env:NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY = 'sb_publishable_browser_test'
$env:BACKEND_API_URL = 'https://api.classroom.invalid'
Set-Location apps/web
npm.cmd ci --strict-peer-deps
npm.cmd run build
node --import ./tests/browser/provider.mjs ./node_modules/next/dist/bin/next start -H 127.0.0.1 -p 3358
```

Open http://127.0.0.1:3358 in a normal Chrome window and repeat in Edge. Sign in as `learner@example.test` with the test-only password `synthetic-success`. Stop both terminals with Ctrl+C when done. This setup is for local synthetic verification.

## Chrome and Edge checklist

1. Record the Windows and browser versions. In Windows **Settings → System → Sound**, select a working input and output device. In **Privacy & security → Microphone**, allow desktop apps to use the microphone. Keep the Windows input and output device names out of shared evidence if they identify the tester.
2. Go to **Ask Anything** and create a synthetic conversation. Check that the browser microphone indicator is idle. Reset the loopback site's microphone permission from the address-bar site controls, or use `chrome://settings/content/microphone` or `edge://settings/content/microphone`. Select **Start microphone** and deny it. The permission-denied message and editable question field should remain. Re-enable the site's permission and repeat.
3. If the browser exposes on-device recognition but lacks the language pack, record the language-pack message. Install a supported pack only if the browser offers it and the tester authorizes the download. If the start button is absent, record the browser as unsupported and verify you can still type and submit a question. The app requires local recognition.
4. Say “What does voltage measure?” and select **Stop recording** if the browser has not already ended the utterance. Verify the microphone indicator clears. Edit the review text, then choose **Use transcript as question**. Check that the conversation has no new turn until you separately choose **Ask tutor**.
5. Start dictation again and cancel. Check the indicator and draft clear. Repeat, then navigate away while listening. Verify the microphone is released and returning starts with a fresh draft.
6. Choose **Read tutor answer**. Verify audible speech, the speaking status starting with playback, and immediate interruption when you stop it or begin dictating. If local narration is unavailable, verify the message is visible and the answer can still be read. A browser can expose speech synthesis with zero local voices. Check Windows' installed speech language and voice settings before retesting.
7. Open **Visual learning**, choose **Read whiteboard step**, and change steps during playback. Check the old narration stops. Turn **Settings → Accessibility → Visual effects → Animation effects** off, or emulate reduced motion in DevTools. Narration should remain available while the Teacher portrait stays static.
8. Record each outcome separately as pass, fail, or blocked with the browser version and reason. Count audible playback and real recognized speech only when observed. Do not attach raw audio, learner data, cookies or credentials.

[Chrome microphone permissions](https://support.google.com/chrome/answer/2693767) · [Windows microphone permissions](https://support.microsoft.com/en-us/windows/privacy/turn-on-app-permissions-for-your-microphone-in-windows) · [On-device recognition](https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognition/processLocally)

## Automated evidence

The browser suite supplies synthetic recognition and synthesis events to verify state transitions, permission and capability error messages, cancellation and transcript confirmation. It exercises the signed gateway and durable tutor flow with a synthetic classroom provider. Synthetic speech tests do not certify the operating-system microphone, language pack or speaker.

For Phase 4B record Windows build, Chrome or Edge build, local language pack, microphone, headphones or speaker, test date and operator. Record each permission, cancellation, no-speech, timeout, transcript, playback interruption, reduced-motion and text-only result separately. Physical acceptance awaits device access.

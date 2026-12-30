# 09 Voice Lifecycle And Switching Safeguards

Apply and reset cancel the current local voice session when the identity changes. The existing session marks itself finished before aborting the browser engine. Late start events check the live flag. Signed tests simulate a delayed speech-start after switching, then exercise normal playback, page changes and pagehide. Physical microphone and speaker verification remain open.

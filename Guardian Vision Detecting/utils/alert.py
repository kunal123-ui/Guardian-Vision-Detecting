import platform
import sys
import os
import time

def play_alert(level='note'):
    '''
    Cross-platform alert. On Windows uses winsound. On other platforms attempts simple audio playback.
    Level: 'critical' or 'note'
    '''
    try:
        if platform.system() == 'Windows':
            import winsound
            if level == 'critical':
                # two quick beeps
                winsound.Beep(1000, 300)
                time.sleep(0.1)
                winsound.Beep(1200, 300)
            else:
                winsound.Beep(800, 200)
        else:
            # Try using simpleaudio if installed
            try:
                import simpleaudio as sa
                # generate a short tone
                frequency = 1000 if level == 'critical' else 800
                fs = 44100
                seconds = 0.3
                t = (sa.numpy.linspace(0, seconds, int(fs*seconds), False))
                note = sa.numpy.sin(frequency * t * 2 * sa.numpy.pi)
                audio = (note * (2**15 - 1) / sa.numpy.max(sa.numpy.abs(note))).astype(sa.numpy.int16)
                play_obj = sa.play_buffer(audio, 1, 2, fs)
                play_obj.wait_done()
            except Exception:
                # fallback: print or system bell
                sys.stdout.write('\a')
                sys.stdout.flush()
    except Exception as e:
        print("[ALERT ERROR]", e)

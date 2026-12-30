import sys
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'qt'))
import engine

class Capture(unittest.TestCase):
    def test_select_adapter(self):
        video,audio,_=engine.dshow('''"Webcam" (video)
"USB2.0 PC CAMERA" (video)
Alternative name "@device_pnp_vid_18ec&pid_5555"
"Internal microphone" (audio)
"USB2.0 PC CAMERA" (audio)''')
        self.assertIn('vid_18ec',video)
        self.assertEqual(audio,'USB2.0 PC CAMERA')

    def test_no_default(self):
        self.assertEqual(engine.dshow('"Webcam" (video)\n"Internal microphone" (audio)')[:2],('',''))
        self.assertFalse(engine.dshow('"ARKMICRO" (audio)\n"ARKMICRO 2" (audio)')[1])

    def test_recording_modes(self):
        for win in (True,False):
            with patch.object(engine,'WIN',win):
                a=engine.command('camera','adapter','test.mkv',True)
                self.assertIn('copy',a)
                self.assertIn('pcm_s16le',a)
                self.assertIn('dshow' if win else 'v4l2',a)
                self.assertNotIn('pcm_s16le',engine.command('camera','','test.mkv',False))

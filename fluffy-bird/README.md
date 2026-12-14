# Fluffy (16 s vertical short film)

A round, too-fluffy chick flaps off its branch and drops into the bush. Then the gust that blows the dandelion seeds puffs up its fluff and carries it into the sky, so it flies after all.

- **Watch:** `fluffy.mp4` (1080×1920, 30 fps, 16.0 s, H.264 + AAC stereo), made for YouTube Shorts and Reels. `poster.jpg` is a thumbnail frame.
- **Made with `/make-the-film`:** everything is drawn in code (Python + pycairo: the chick's fur is ~900 strokes per frame), and the sound is synthesised on the same clock (`score.py`: plucked tune, birdsong, peeps, wing flutters, the falling whistle, the bush "boing", the gust, dandelion sparkles, the fluff "fwoomp").
- **Rebuild:** `sh build.sh 1080 30 fluffy.mp4` (needs `pip install pycairo numpy pillow` and ffmpeg; about 1 minute on 4 CPU cores). `python3 film.py still 9.2 frame.png` renders one frame.

Checked: the delivered file decodes cleanly, video and audio are both exactly 16.0 s, loudness −17.4 LUFS with peaks at −3.2 dBFS (headroom), and frames decoded from the file at the first and last frame, the jump, the fall, the landing, the puff-up, the lift and the flight all show the story. Not checked: how the sound actually sounds (I cannot listen to audio), so the mix balance and feel are unheard.

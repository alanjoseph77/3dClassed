# python3 kit/render.py <episode> [--scale 0.5] (--frames a:b --out seg.mp4 | --at T --png f.png)
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core
if __name__ == '__main__':
    core.main()

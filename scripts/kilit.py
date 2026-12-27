"""Ekran karti kilidi: python kilit.py komut... (ayni anda tek render)"""
import fcntl, subprocess, sys
with open("/tmp/ev3d_render.lock", "w") as f:
    fcntl.flock(f, fcntl.LOCK_EX); sys.exit(subprocess.run(sys.argv[1:]).returncode)

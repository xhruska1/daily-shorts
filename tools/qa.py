"""Quality checks for a finished short.
usage: python tools/qa.py daily/<ep>/final.mp4 [min_s] [max_s]
Prints a report, writes <ep>/qa_sheet.jpg (one frame every 2 s) and exits 1 on a hard failure."""
import os, re, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "daily", "lib"))
from common import FF

def run(args):
    return subprocess.run([FF, "-hide_banner"] + args, capture_output=True, text=True, encoding="utf8", errors="replace").stderr

def main():
    path = sys.argv[1]; lo = float(sys.argv[2]) if len(sys.argv) > 2 else 25; hi = float(sys.argv[3]) if len(sys.argv) > 3 else 62
    info = run(["-i", path])
    fails = []
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", info); dur = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]) if m else 0
    v = re.search(r"Video: h264.*?(\d{3,4})x(\d{3,4})", info)
    a = "Audio:" in info
    print(f"duration {dur:.2f}s  video {'h264 ' + v[1] + 'x' + v[2] if v else 'MISSING'}  audio {'yes' if a else 'MISSING'}")
    if not (lo <= dur <= hi): fails.append(f"duration {dur:.1f}s outside {lo}-{hi}s")
    if not v or (v[1], v[2]) != ("1080", "1920"): fails.append("video is not h264 1080x1920")
    if not a: fails.append("no audio stream")
    ld = run(["-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"])
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", ld); pk = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", ld)
    if I:
        print(f"loudness {I[-1]} LUFS, true peak {pk[-1] if pk else '?'} dBFS")
        if float(I[-1]) < -20 or float(I[-1]) > -11: fails.append(f"loudness {I[-1]} LUFS (want about -14..-16)")
    bd = run(["-i", path, "-vf", "blackdetect=d=0.3:pix_th=0.04", "-an", "-f", "null", "-"])
    blacks = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", bd)
    if blacks: fails.append(f"black segments: {blacks}")
    fr = run(["-i", path, "-vf", "freezedetect=n=0.0005:d=1.5", "-an", "-f", "null", "-"])
    frozen = re.findall(r"freeze_start: ([\d.]+)", fr)
    if frozen: print(f"WARNING frozen picture from {frozen} (every hold should move)")
    sheet = os.path.join(os.path.dirname(path), "qa_sheet.jpg")
    run(["-y", "-v", "error", "-i", path, "-vf", "fps=1/2,scale=270:480,tile=8x4", "-frames:v", "1", sheet])
    print("sheet:", sheet)
    if fails:
        print("FAIL:\n - " + "\n - ".join(fails)); sys.exit(1)
    print("OK")

if __name__ == "__main__":
    main()

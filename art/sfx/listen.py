# puts the takes together the way the game does and writes one short fight per race to art/out/sfx/listen, so somebody can
# judge the sounds before anything is uploaded: a miss, three light hits, a heavy one, a block, the magic, a finisher
import json
import os
import subprocess

import numpy as np

from build import OUT, ROOT, write
from check import places, read
from dsp import SR, peak_at

LISTEN = os.path.join(OUT, "listen")
CONTACT = 0.12


def main():
    data = json.loads(subprocess.run(["lune", "run", "art/sfx/map.luau"], cwd=ROOT, capture_output=True, check=True, text=True).stdout)
    files, takes, turn = {}, {}, {}
    for name, bank, pairs, _ in places():
        files.setdefault(bank, None)
        if files[bank] is None:
            files[bank] = read(os.path.join(OUT, f"fae_sfx_{bank}.flac"))
        takes[name] = [files[bank][round(a * SR) : round(b * SR)] for a, b in pairs]

    def next_(name):
        turn[name] = turn.get(name, -1) + 1
        return takes[name][turn[name] % len(takes[name])]

    def put(track, cue, at, contact=None):
        for one in cue:
            x = next_(one["sound"])
            start = at
            if contact:
                start = at + max(contact - data["lead"] - peak_at(x), 0)
                x = x[int(max(peak_at(x) - contact + data["lead"], 0) * SR) :]
            i = int(start * SR)
            track[i : i + len(x)] += x * one["volume"] * data["bus"]

    os.makedirs(LISTEN, exist_ok=True)
    for race, cues in sorted(data["races"].items()):
        track, blows, at = np.zeros(int(13 * SR)), [], 0.3

        def blow(swing, hit, rest):
            nonlocal at
            put(track, cues[swing], at, CONTACT)
            if hit:
                put(track, cues[hit], at + CONTACT)
                blows.append((hit, at + CONTACT))
            at += rest

        blow("swing_medium", None, 0.9)
        blow("swing_light", "hit_light", 0.4)
        blow("swing_medium", "hit_light", 0.45)
        blow("swing_light", "hit_light", 0.5)
        blow("swing_heavy", "hit_heavy", 1.1)
        blow("swing_medium", "block", 0.9)
        put(track, cues["warn_heavy"], at)
        at += 1.0
        put(track, cues["cast"], at)
        at += 0.7
        blow("swing_medium", "burst", 1.9)
        blow("swing_heavy", "hit_finisher", 2.2)
        track = track[: int(at * SR)]
        top = 20 * np.log10(np.max(np.abs(track)))
        # how much louder the blow is than the air before it, from the 20 ms on each side of contact
        jump = [
            10 * np.log10(np.mean(track[int(t * SR) : int((t + 0.02) * SR)] ** 2) / np.mean(track[int((t - 0.03) * SR) : int((t - 0.01) * SR)] ** 2))
            for name, t in blows
            if name.startswith("hit")
        ]
        write(os.path.join(LISTEN, f"{race}.flac"), track * min(1, 0.89 / np.max(np.abs(track))))
        print(f"{race:10} peak {top:5.1f} dB, blows stand {min(jump):.0f} to {max(jump):.0f} dB above their whoosh")


if __name__ == "__main__":
    main()

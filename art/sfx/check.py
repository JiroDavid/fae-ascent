# measures the finished files, not the recipes: reads them back the way a player would and cuts them at the times the game
# uses. This says whether a sound is clean, on time and varied. Whether it is any good only a person can say
import json
import os
import re
import subprocess
import sys

import numpy as np

from build import DATA, OUT
from dsp import SR, high, loudest, peak_at


def read(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-"], capture_output=True, check=True)
    return np.frombuffer(raw.stdout, "<f4").astype(float)


def places():
    text = open(DATA).read()
    for name, body in re.findall(r"^\t(\w+) = \{(.*?)^\t\},", text, re.S | re.M):
        bank = re.search(r'bank = "(\w+)"', body)[1]
        takes = re.search(r"takes = \{(.*?)\},?\s*(?:peak|$)", body, re.S)[1]
        peak = re.search(r"peak = \{(.*?)\}", body, re.S)
        pairs = [(float(a), float(b)) for a, b in re.findall(r"\{\s*([\d.]+),\s*([\d.]+)\s*\}", takes)]
        yield name, bank, pairs, [float(p) for p in re.findall(r"[\d.]+", peak[1])] if peak else None


def shares(x):
    power = np.abs(np.fft.rfft(x)) ** 2
    f = np.fft.rfftfreq(len(x), 1 / SR)
    whole = power.sum()
    middle = (power * f).sum() / whole
    return middle, power[f < 200].sum() / whole, power[(f >= 200) & (f < 2000)].sum() / whole, power[f >= 2000].sum() / whole


# what a sound is like to the ear, roughly: how loud 24 bands are in 6 slices of time
def picture(x):
    edges = np.geomspace(60, 14000, 25)
    out = []
    for part in np.array_split(np.pad(x, (0, max(0, 6 * 1024 - len(x)))), 6):
        power = np.abs(np.fft.rfft(part * np.hanning(len(part)))) ** 2
        f = np.fft.rfftfreq(len(part), 1 / SR)
        out += [10 * np.log10(power[(f >= a) & (f < b)].sum() / len(part) + 1e-7) for a, b in zip(edges, edges[1:])]
    return np.array(out)


def alike(a, b):
    n = max(len(a), len(b))
    size = 2 * n
    cross = np.fft.irfft(np.fft.rfft(a, size) * np.conj(np.fft.rfft(b, size)))
    return np.max(np.abs(cross)) / np.sqrt((a**2).sum() * (b**2).sum())


def main():
    banks, wrong, report, pictures = {}, [], {}, {}
    head = f"{'sound':20}{'n':>2} {'length s':>11} {'peak dB':>8} {'50 ms dB':>9} {'start ms':>9} {'middle Hz':>10} {'low/mid/high %':>15} {'alike':>6} {'loudest at ms':>14}"
    print(head)
    for name, bank, takes, peaks in places():
        if bank not in banks:
            banks[bank] = read(os.path.join(OUT, f"fae_sfx_{bank}.flac"))
        whole = banks[bank]
        cuts = [whole[round(a * SR) : round(b * SR)] for a, b in takes]
        tops, louds, starts, spectra, tells = [], [], [], [], []
        for i, (x, (a, b)) in enumerate(zip(cuts, takes)):
            top = np.max(np.abs(x))
            tops.append(20 * np.log10(top))
            louds.append(loudest(x))
            starts.append(np.nonzero(np.abs(x) > top * 0.01)[0][0] / SR * 1000)
            spectra.append(shares(x))
            tells.append(peak_at(x))
            silent = np.max(np.abs(whole[round(b * SR) + 2 : round((b + 0.15) * SR)]))
            say = lambda what: wrong.append(f"{name} {i + 1}: {what}")
            if tops[-1] > -1:
                say(f"peak {tops[-1]:.1f} dB")
            if starts[-1] > 6:
                say(f"starts after {starts[-1]:.1f} ms")
            if np.abs(x[-20:]).max() > 0.004 or silent > 0.0005:
                say("does not end in silence")
            if name != "low" and loudest(high(x, 250, 4)) < louds[-1] - 12:
                say("is mostly too deep for the speaker of a phone")
            if abs(x.mean()) > 0.003:
                say("is off centre")
            if peaks and abs(peaks[i] - tells[-1]) > 0.004:
                say("the peak in the data is not where the sound is loudest")
            if peaks and loudest(x[round((tells[-1] + 0.12) * SR) :]) > louds[-1] - 6 and "swing_heavy" not in name:
                say("is still loud long after its peak")
        if max(louds) - min(louds) > 0.5:
            wrong.append(f"{name}: variants differ by {max(louds) - min(louds):.1f} dB")
        same = max([alike(a, b) for i, a in enumerate(cuts) for b in cuts[i + 1 :]], default=0)
        if same > 0.9:
            wrong.append(f"{name}: two variants are nearly the same, {same:.2f}")
        lengths = [b - a for a, b in takes]
        s = np.mean(spectra, axis=0)
        when = "-".join(f"{p * 1000:.0f}" for p in (min(tells), max(tells))) if peaks else ""
        print(
            f"{name:20}{len(takes):2} {min(lengths):5.2f}-{max(lengths):4.2f} {max(tops):8.1f} {np.mean(louds):9.1f} {max(starts):9.1f} {s[0]:10.0f}"
            f" {s[1] * 100:5.0f}{s[2] * 100:5.0f}{s[3] * 100:5.0f} {same:6.2f} {when:>14}"
        )
        report[name] = {"bank": bank, "lengths": lengths, "peak_db": tops, "loudest_50ms_db": louds, "start_ms": starts, "middle_hz": s[0], "alike": same}
        pictures[name] = [picture(x) for x in cuts]

    # a race must be told apart by ear: each variant's nearest other sound should be of its own race
    for what in ("swing", "hit", "cast", "burst"):
        all_ = [(n.rsplit("_", 1)[0], p) for n, ps in pictures.items() if report[n]["bank"] == "races" and n.endswith("_" + what) for p in ps]
        right = 0
        for i, (race, p) in enumerate(all_):
            near = min((np.linalg.norm(p - q), other) for j, (other, q) in enumerate(all_) if j != i)[1]
            right += near == race
        print(f"{what}: {right} of {len(all_)} are closest to another take of the same race")
        if right < len(all_) * 0.9:
            wrong.append(f"races are hard to tell apart in {what}")
    # hit, miss and block, and the three warnings, are answers to different questions
    for group in (("contact_blade", "body", "block", "perfect", "deflect", "hurt", "swing_medium"), ("warn_light", "warn_heavy", "warn_ranged")):
        for i, a in enumerate(group):
            for b in group[i + 1 :]:
                inside = max(np.linalg.norm(p - q) for n in (a, b) for p in pictures[n] for q in pictures[n])
                between = min(np.linalg.norm(p - q) for p in pictures[a] for q in pictures[b])
                if between <= inside:
                    wrong.append(f"{a} and {b} are too close: {between:.0f} against {inside:.0f} inside")
    for bank, x in banks.items():
        path = os.path.join(OUT, f"fae_sfx_{bank}.flac")
        text = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
        lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", text)[-1]
        true = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", text)[-1]
        if float(true) > -1:
            wrong.append(f"{bank}: true peak {true} dB")
        print(f"{bank}: {len(x) / SR:.1f} s, {lufs} LUFS, true peak {true} dB, {os.path.getsize(path) / 1e6:.2f} MB")
    with open(os.path.join(OUT, "measured.json"), "w") as file:
        json.dump(report, file, indent=1, default=float)
    print(f"{len(wrong)} wrong")
    for line in wrong:
        print("  " + line)
    print("nobody has listened to these sounds")
    sys.exit(1 if wrong else 0)


if __name__ == "__main__":
    main()

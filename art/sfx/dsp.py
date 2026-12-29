# building blocks for the sounds of art/sfx: nothing here is a recording, every sample is computed
import zlib

import numpy as np
from scipy import signal

SR = 44100
TAU = 2 * np.pi


def rng_of(name, variant):
    return np.random.default_rng(zlib.crc32(f"{name}/{variant}".encode()))


def times(dur):
    return np.arange(int(dur * SR)) / SR


def near(rng, value, spread=0.08):
    return value * np.exp(rng.uniform(-spread, spread))


def mix(*parts):
    out = np.zeros(max(int(at * SR) + len(x) for at, x in parts))
    for at, x in parts:
        start = int(at * SR)
        out[start : start + len(x)] += x
    return out


def low(x, f, order=2):
    return signal.sosfilt(signal.butter(order, min(f, SR * 0.45), "low", fs=SR, output="sos"), x)


def high(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, "high", fs=SR, output="sos"), x)


def band(x, a, b, order=2):
    return signal.sosfilt(signal.butter(order, [a, min(b, SR * 0.45)], "band", fs=SR, output="sos"), x)


def drive(x, amount):
    return np.tanh(x * amount) / np.tanh(amount)


def fall(t, decay, attack=0.0005):
    return np.minimum(t / attack, 1) * np.exp(-np.maximum(t - attack, 0) / decay)


# rises to 1 at peak and dies away after it
def swell(t, peak, after, power=2.0):
    up = np.clip(t / peak, 0, 1) ** power
    return np.where(t < peak, up, np.exp(-np.maximum(t - peak, 0) / after))


def white(rng, n):
    return rng.standard_normal(n)


# slow random movement between 0 and 1
def wander(rng, n, rate):
    count = max(4, int(n / SR * rate) + 4)
    points = rng.uniform(0, 1, count)
    return np.interp(np.linspace(0, count - 1.001, n), np.arange(count), points)


# noise through a filter whose middle moves: centre is one frequency per sample, wide is in octaves
def moving(rng, centre, wide):
    n = len(centre)
    size, hop = 1024, 128
    pad = size
    x = white(rng, n + 2 * pad)
    c = np.pad(centre, pad, mode="edge")
    f, at, z = signal.stft(x, SR, nperseg=size, noverlap=size - hop, boundary=None, padded=False)
    middle = np.interp(at * SR, np.arange(len(c)), c)
    octaves = np.log2(np.maximum(f, 20)[:, None] / middle[None, :])
    z *= np.exp(-0.5 * (octaves / (wide / 2)) ** 2)
    _, y = signal.istft(z, SR, nperseg=size, noverlap=size - hop, boundary=False)
    start = pad - size // 2 + size // 2
    y = y[start : start + n]
    y = np.pad(y, (0, n - len(y)))
    return y / (np.sqrt(np.mean(y**2)) + 1e-9)


# ringing bodies: list of (frequency, loudness, decay)
def ring(dur, modes, rng=None, wobble=0.0):
    t = times(dur)
    out = np.zeros(len(t))
    for f, a, d in modes:
        if rng is not None and wobble:
            f = near(rng, f, wobble)
        if f < SR * 0.45:
            out += a * np.sin(TAU * f * t) * np.exp(-t / d)
    return out


def glide(t, f):
    return np.sin(TAU * np.cumsum(np.broadcast_to(f, t.shape)) / SR)


# a falling thump, from start down to end hertz
def thump(dur, start, end, bend, decay):
    t = times(dur)
    return glide(t, end + (start - end) * np.exp(-t / bend)) * fall(t, decay, 0.0015)


def click(rng, dur, a, b, decay):
    t = times(dur)
    return band(white(rng, len(t)), a, b) * fall(t, decay, 0.0003)


# many small events: rate is how many a second at a moment, make returns one of them
def scatter(rng, dur, rate, make):
    out = np.zeros(int((dur + 0.4) * SR))
    at = 0.0
    while True:
        at += rng.exponential(1 / max(rate(at), 0.5))
        if at >= dur:
            return out[: int(dur * SR)]
        x = make(at)
        start = int(at * SR)
        end = min(len(out), start + len(x))
        out[start:end] += x[: end - start]


def crackle(rng, dur, rate, a=1500, b=7000):
    def one(_):
        size = rng.uniform(0.002, 0.007)
        return click(rng, size * 5, a, b, size) * rng.uniform(0.15, 1) ** 2

    return scatter(rng, dur, rate, one)


def bubbles(rng, dur, rate, a=350, b=1600):
    def one(_):
        f = np.exp(rng.uniform(np.log(a), np.log(b)))
        t = times(0.09)
        return glide(t, f * (1 + 6 * t)) * fall(t, 0.018 * (700 / f) ** 0.4, 0.002) * rng.uniform(0.2, 1)

    return scatter(rng, dur, rate, one)


def pebbles(rng, dur, rate, a=350, b=1800):
    def one(_):
        f = np.exp(rng.uniform(np.log(a), np.log(b)))
        d = rng.uniform(0.004, 0.012)
        return (ring(d * 6, [(f, 1, d), (f * 1.73, 0.6, d * 0.7), (f * 2.41, 0.4, d * 0.5)]) + click(rng, d * 6, a, b * 2, d * 0.4)) * rng.uniform(
            0.1, 1
        ) ** 1.5

    return scatter(rng, dur, rate, one)


# a plucked string
def pluck(rng, f, dur, bright=0.5, hold=0.996):
    n = int(dur * SR)
    delay = SR / f - 0.5
    whole = int(delay)
    part = delay - whole
    burst = np.zeros(n)
    size = min(whole, n)
    burst[:size] = low(white(rng, size), 1200 + 8000 * bright)
    a = np.zeros(whole + 3)
    a[0] = 1
    a[whole] -= hold * 0.5 * (1 - part)
    a[whole + 1] -= hold * 0.5
    a[whole + 2] -= hold * 0.5 * part
    y = signal.lfilter([1], a, burst)
    return y / (np.max(np.abs(y)) + 1e-9)


# a throat: a rough pulse through a few resonances. f0 is one pitch per sample
def voice(rng, f0, formants, rough=0.3, breath=0.2):
    n = len(f0)
    shake = 1 + rough * (wander(rng, n, 45) - 0.5) * 0.7
    phase = np.cumsum(f0 * shake) / SR
    pulse = signal.sawtooth(TAU * phase) + 0.6 * signal.sawtooth(TAU * phase * 0.5)
    pulse *= 1 - rough * wander(rng, n, 30)
    source = pulse + breath * white(rng, n)
    out = np.zeros(n)
    for f, wide, a in formants:
        out += a * band(source, max(f - wide / 2, 25), f + wide / 2, 1)
    return drive(out / (np.sqrt(np.mean(out**2)) + 1e-9) * 0.5, 1.8)


# a short room behind the sound
def room(rng, x, time, amount, tone=4000):
    n = int(time * 2.2 * SR)
    t = np.arange(n) / SR
    tail = low(white(rng, n), tone) * np.exp(-t / (time / 3))
    tail[: int(0.004 * SR)] = 0
    tail /= np.sqrt(np.sum(tail**2))
    wet = signal.fftconvolve(x, tail)
    dry = np.pad(x, (0, len(wet) - len(x)))
    return dry + wet * amount


def loudest(x, window=0.05):
    n = int(window * SR)
    if len(x) < n:
        x = np.pad(x, (0, n - len(x)))
    power = np.convolve(x**2, np.ones(n) / n, "valid")
    return 10 * np.log10(np.max(power) + 1e-12)


def peak_at(x, window=0.02):
    n = int(window * SR)
    power = np.convolve(x**2, np.ones(n) / n, "same")
    return int(np.argmax(power)) / SR


# cuts the silence, takes away rumble below hearing and closes both ends
def finish(x, out=0.03):
    x = high(np.pad(x, (0, int(0.02 * SR))), 28)
    top = np.max(np.abs(x))
    loud = np.nonzero(np.abs(x) > top * 0.012)[0]
    x = x[max(0, loud[0] - int(0.0005 * SR)) :]
    loud = np.nonzero(np.abs(x) > top * 0.003)[0]
    x = x[: min(len(x), loud[-1] + int(0.01 * SR))]
    a, b = int(0.0005 * SR), min(int(out * SR), len(x) // 3)
    x[:a] *= np.linspace(0, 1, a)
    x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b)) ** 2
    return x


# as loud as asked, held under the ceiling by rounding off the highest peaks a little
def level(x, target, ceiling=-2.2):
    top = 10 ** (ceiling / 20)
    x = x / np.max(np.abs(x))
    for _ in range(12):
        x = x * 10 ** ((target - loudest(x)) / 20)
        over = np.abs(x) > top * 0.6
        knee = top * 0.6
        x[over] = np.sign(x[over]) * (knee + (top - knee) * np.tanh((np.abs(x[over]) - knee) / (top - knee)))
        if abs(loudest(x) - target) < 0.1:
            break
    return x

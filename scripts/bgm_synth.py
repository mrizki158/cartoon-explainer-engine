"""Procedural royalty-free BGM synthesizer (48 kHz stereo WAV, VO-friendly).
Inspired by kartun-kertas/tools/sintesis.py, expanded with multiple episode moods
so every episode gets a matching soundtrack instead of repeating one track.

Usage:
    python scripts/bgm_synth.py --list
    python scripts/bgm_synth.py --mood cozy-night --duration 76 --out public/assets/bgm/bgm_ep4_cozy_night.wav
    python scripts/bgm_synth.py --mood curious-science --duration 20 --out public/assets/bgm/sample_curious_science.wav
"""
import argparse
import wave
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT_DIR = ROOT / "public" / "assets" / "bgm"
SR = 48000


def lowpass_1pole(x: np.ndarray, cutoff_hz: float) -> np.ndarray:
    """Fast deterministic 1-pole IIR low-pass filter using pure numpy."""
    rc = 1.0 / (2.0 * np.pi * cutoff_hz)
    dt = 1.0 / SR
    alpha = dt / (rc + dt)
    out = np.empty_like(x)
    y = 0.0
    # Vectorized chunked approximation via FFT for clean zero-phase smoothness
    freqs = np.fft.rfftfreq(len(x), d=1.0 / SR)
    X = np.fft.rfft(x)
    H = 1.0 / np.sqrt(1.0 + (freqs / cutoff_hz) ** 4)
    out = np.fft.irfft(X * H, n=len(x))
    return out


def highpass_fft(x: np.ndarray, cutoff_hz: float) -> np.ndarray:
    freqs = np.fft.rfftfreq(len(x), d=1.0 / SR)
    X = np.fft.rfft(x)
    H = 1.0 / np.sqrt(1.0 + (cutoff_hz / np.maximum(freqs, 1e-6)) ** 4)
    H[0] = 0.0
    return np.fft.irfft(X * H, n=len(x))


def add_stereo_reverb(left: np.ndarray, right: np.ndarray, wet: float = 0.24) -> tuple[np.ndarray, np.ndarray]:
    """Simple multi-tap stereo delay room ambience (deterministic, warm)."""
    l_out = left.copy()
    r_out = right.copy()
    taps = [
        (0.071, 0.36, 0.14),
        (0.119, 0.16, 0.30),
        (0.183, 0.22, 0.18),
        (0.271, 0.12, 0.16),
    ]
    n = len(left)
    for delay_s, gl, gr in taps:
        d = int(delay_s * SR)
        if d < n:
            l_out[d:] += left[:-d] * (wet * gl) + right[:-d] * (wet * gl * 0.35)
            r_out[d:] += right[:-d] * (wet * gr) + left[:-d] * (wet * gr * 0.35)
    return l_out, r_out


def save_stereo_wav(path: Path, left: np.ndarray, right: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    # Normalize peak to -3 dBFS so Remotion volume scaling (0.10-0.18) is predictable
    peak = max(float(np.max(np.abs(left))), float(np.max(np.abs(right))), 1e-6)
    scale = 0.70 / peak
    l16 = np.clip(left * scale, -0.98, 0.98)
    r16 = np.clip(right * scale, -0.98, 0.98)
    interleaved = np.empty(len(l16) * 2, dtype=np.int16)
    interleaved[0::2] = (l16 * 32767.0).astype(np.int16)
    interleaved[1::2] = (r16 * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(interleaved.tobytes())


def apply_fades(left: np.ndarray, right: np.ndarray, fade_in: float = 0.8, fade_out: float = 1.6) -> tuple[np.ndarray, np.ndarray]:
    n = len(left)
    fi = min(int(fade_in * SR), n // 4)
    fo = min(int(fade_out * SR), n // 3)
    if fi > 0:
        env_in = np.linspace(0.0, 1.0, fi) ** 1.4
        left[:fi] *= env_in
        right[:fi] *= env_in
    if fo > 0:
        env_out = np.linspace(1.0, 0.0, fo) ** 1.6
        left[-fo:] *= env_out
        right[-fo:] *= env_out
    return left, right


def rhodes_note(freq: float, dur: float) -> np.ndarray:
    """Warm Fender-Rhodes-style electric piano tine + mellow body."""
    t = np.arange(int(dur * SR)) / SR
    attack = np.minimum(1.0, t / 0.014)
    body = np.sin(2 * np.pi * freq * t) * np.exp(-t * 1.45)
    tine = 0.22 * np.sin(2 * np.pi * (freq * 2.0) * t) * np.exp(-t * 5.2)
    bell = 0.06 * np.sin(2 * np.pi * (freq * 4.0) * t) * np.exp(-t * 12.0)
    trem = 1.0 + 0.045 * np.sin(2 * np.pi * 3.2 * t)
    return attack * trem * (body + tine + bell)


def build_cozy_night(dur: float) -> tuple[np.ndarray, np.ndarray]:
    """Warm lo-fi night Rhodes chords + gentle sub-bass + soft night sparkle (76 BPM, Fmaj7)."""
    n = int(np.ceil((dur + 0.5) * SR))
    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)
    rng = np.random.default_rng(104)

    bpm = 76.0
    bar_s = (60.0 / bpm) * 4.0
    # Cozy dreamy maj7 / min9 progression: Fmaj7 -> Em7 -> Dm9 -> Cmaj7
    chords = [
        [174.61, 220.00, 261.63, 329.63, 392.00],  # Fmaj9
        [164.81, 196.00, 246.94, 293.66, 392.00],  # Em7
        [146.83, 220.00, 261.63, 329.63, 349.23],  # Dm9
        [130.81, 196.00, 246.94, 293.66, 329.63],  # Cmaj9
    ]
    roots = [87.31, 82.41, 73.42, 65.41]  # F2, E2, D2, C2

    bar = 0
    t_bar = 0.0
    while t_bar < dur:
        ch = chords[bar % len(chords)]
        root = roots[bar % len(roots)]

        # Warm strummed Rhodes chord on beat 1 (slight human strum offset)
        for ci, f in enumerate(ch):
            start = int((t_bar + ci * 0.032) * SR)
            note_dur = min(bar_s * 1.08, dur - t_bar + 0.3)
            if start < n and note_dur > 0.1:
                sig = rhodes_note(f, note_dur) * 0.13
                m = min(len(sig), n - start)
                pan = 0.35 + 0.30 * (ci / max(1, len(ch) - 1))
                left[start:start + m] += sig[:m] * (1.0 - pan * 0.45)
                right[start:start + m] += sig[:m] * (0.55 + pan * 0.45)

        # Gentle Rhodes echo melody on beat 2.5 and beat 4
        for offset_beats, note_idx, amp in [(2.5, 3, 0.095), (3.5, 4, 0.085)]:
            t_hit = t_bar + offset_beats * (60.0 / bpm)
            start = int(t_hit * SR)
            if start < n and t_hit < dur:
                sig = rhodes_note(ch[note_idx] * 2.0, 1.35) * amp
                m = min(len(sig), n - start)
                if offset_beats < 3.0:
                    left[start:start + m] += sig[:m] * 0.85
                    right[start:start + m] += sig[:m] * 0.55
                else:
                    left[start:start + m] += sig[:m] * 0.55
                    right[start:start + m] += sig[:m] * 0.85

        # Soft round sub-bass on beat 1 and beat 3
        for b_off, b_amp in [(0.0, 0.24), (2.0, 0.16)]:
            start = int((t_bar + b_off * (60.0 / bpm)) * SR)
            b_len = min(int(1.65 * SR), n - start)
            if b_len > 0:
                tt = np.arange(b_len) / SR
                bs = (
                    np.sin(2 * np.pi * root * tt)
                    + 0.18 * np.sin(2 * np.pi * root * 2.0 * tt)
                ) * np.minimum(1.0, tt / 0.04) * np.exp(-tt * 1.9) * b_amp
                left[start:start + b_len] += bs
                right[start:start + b_len] += bs

        # Soft muted brush tick on beats 2 & 4 (subtle cozy lofi pulse)
        for b_off in [1.0, 3.0]:
            start = int((t_bar + b_off * (60.0 / bpm)) * SR)
            k_len = min(int(0.09 * SR), n - start)
            if k_len > 0:
                tt = np.arange(k_len) / SR
                sh = rng.standard_normal(k_len) * np.exp(-tt * 42.0) * 0.032
                left[start:start + k_len] += sh
                right[start:start + k_len] += sh * 0.9

        bar += 1
        t_bar += bar_s

    # Very subtle warm analog vinyl air (barely audible texture)
    air = lowpass_1pole(highpass_fft(rng.standard_normal(n), 320.0), 2600.0) * 0.008
    left += air
    right += air * 0.95

    left, right = add_stereo_reverb(left, right, wet=0.28)
    left = lowpass_1pole(left, 3600.0)
    right = lowpass_1pole(right, 3600.0)
    return apply_fades(left, right)


def build_curious_science(dur: float) -> tuple[np.ndarray, np.ndarray]:
    """Playful warm marimba + kalimba + soft bass (96 BPM, C major), clean explainer groove."""
    n = int(np.ceil((dur + 0.5) * SR))
    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)
    beat = 60.0 / 96.0
    chords = [
        [261.63, 329.63, 392.00, 493.88],  # Cmaj7
        [220.00, 261.63, 329.63, 392.00],  # Am7
        [174.61, 220.00, 261.63, 329.63],  # Fmaj7
        [196.00, 246.94, 293.66, 392.00],  # G6
    ]
    pattern = [0, 2, 1, 3, 2, 1, 3, 2]
    step = 0
    t_pos = 0.0
    while t_pos < dur:
        ch = chords[(step // 8) % len(chords)]
        idx = int(t_pos * SR)
        note = ch[pattern[step % len(pattern)]]
        nt_len = min(int(0.36 * SR), n - idx)
        if nt_len > 0:
            tt = np.arange(nt_len) / SR
            pl = (
                np.sin(2 * np.pi * note * tt)
                + 0.24 * np.sin(2 * np.pi * note * 2.0 * tt) * np.exp(-tt * 22.0)
            ) * np.minimum(1.0, tt / 0.004) * np.exp(-tt * 9.5) * 0.18
            pan_l = 0.82 if step % 2 == 0 else 0.58
            pan_r = 0.58 if step % 2 == 0 else 0.82
            left[idx:idx + nt_len] += pl * pan_l
            right[idx:idx + nt_len] += pl * pan_r
        if step % 4 == 0:
            b_len = min(int(0.65 * SR), n - idx)
            if b_len > 0:
                tt = np.arange(b_len) / SR
                bs = np.sin(2 * np.pi * (ch[0] / 2.0) * tt) * np.exp(-tt * 4.0) * 0.22
                left[idx:idx + b_len] += bs
                right[idx:idx + b_len] += bs
        step += 1
        t_pos += beat / 2.0

    left, right = add_stereo_reverb(left, right, wet=0.22)
    left = lowpass_1pole(left, 4600.0)
    right = lowpass_1pole(right, 4600.0)
    return apply_fades(left, right)


def build_space_ambient(dur: float) -> tuple[np.ndarray, np.ndarray]:
    """Dreamy cosmic synth pad + crystalline arpeggio (68 BPM, D minor / F major)."""
    n = int(np.ceil((dur + 0.5) * SR))
    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)
    t_all = np.arange(n) / SR

    # Lush evolving pad (Dm9 -> Bbmaj7 -> Fmaj7 -> Csus4)
    bar_s = (60.0 / 68.0) * 4.0
    pad_chords = [
        [146.83, 220.00, 261.63, 329.63],
        [116.54, 174.61, 220.00, 293.66],
        [174.61, 220.00, 261.63, 329.63],
        [130.81, 174.61, 196.00, 261.63],
    ]
    bar = 0
    t_bar = 0.0
    while t_bar < dur:
        ch = pad_chords[bar % len(pad_chords)]
        start = int(t_bar * SR)
        plen = min(int((bar_s + 0.8) * SR), n - start)
        if plen > 0:
            tt = np.arange(plen) / SR
            env = np.sin(np.pi * np.minimum(1.0, tt / (bar_s + 0.8))) ** 1.3
            for ci, f in enumerate(ch):
                detune_l = f * (1.0 - 0.0022)
                detune_r = f * (1.0 + 0.0022)
                left[start:start + plen] += np.sin(2 * np.pi * detune_l * tt) * env * 0.07
                right[start:start + plen] += np.sin(2 * np.pi * detune_r * tt) * env * 0.07
        # Delicate star-bell arpeggio
        for step_i in range(4):
            h_start = int((t_bar + step_i * (bar_s / 4.0)) * SR)
            hlen = min(int(1.6 * SR), n - h_start)
            if hlen > 0:
                tt = np.arange(hlen) / SR
                f = ch[step_i % len(ch)] * 2.0
                bell = (np.sin(2 * np.pi * f * tt) + 0.15 * np.sin(2 * np.pi * f * 3.0 * tt) * np.exp(-tt * 8.0)) * np.exp(-tt * 2.4) * 0.075
                left[h_start:h_start + hlen] += bell * (0.85 if step_i % 2 == 0 else 0.45)
                right[h_start:h_start + hlen] += bell * (0.45 if step_i % 2 == 0 else 0.85)
        bar += 1
        t_bar += bar_s

    # Slow breathing stereo LFO shimmer
    lfo = 0.90 + 0.10 * np.sin(2 * np.pi * 0.18 * t_all)
    left *= lfo
    right *= (1.80 - lfo)
    left, right = add_stereo_reverb(left, right, wet=0.35)
    left = lowpass_1pole(left, 3200.0)
    right = lowpass_1pole(right, 3200.0)
    return apply_fades(left, right, fade_in=1.2, fade_out=2.0)


def build_mystery_chill(dur: float) -> tuple[np.ndarray, np.ndarray]:
    """Curious late-night plucked minor groove (88 BPM, A minor) for insomnia/mystery hooks."""
    n = int(np.ceil((dur + 0.5) * SR))
    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)
    beat = 60.0 / 88.0
    chords = [
        [220.00, 261.63, 329.63, 392.00],  # Am7
        [174.61, 220.00, 261.63, 329.63],  # Fmaj7
        [146.83, 174.61, 220.00, 261.63],  # Dm7
        [164.81, 196.00, 246.94, 329.63],  # Em7
    ]
    step = 0
    t_pos = 0.0
    while t_pos < dur:
        ch = chords[(step // 8) % len(chords)]
        idx = int(t_pos * SR)
        if step % 2 == 0 or step % 8 in (3, 7):
            note = ch[(step * 3) % 4]
            nt_len = min(int(0.42 * SR), n - idx)
            if nt_len > 0:
                tt = np.arange(nt_len) / SR
                pl = (np.sin(2 * np.pi * note * tt) + 0.16 * np.sin(2 * np.pi * note * 3.0 * tt) * np.exp(-tt * 18.0)) * np.exp(-tt * 6.8) * 0.16
                left[idx:idx + nt_len] += pl * (0.75 if step % 3 == 0 else 0.55)
                right[idx:idx + nt_len] += pl * (0.55 if step % 3 == 0 else 0.75)
        if step % 4 == 0:
            b_len = min(int(0.8 * SR), n - idx)
            if b_len > 0:
                tt = np.arange(b_len) / SR
                bs = np.sin(2 * np.pi * (ch[0] / 2.0) * tt) * np.exp(-tt * 3.0) * 0.22
                left[idx:idx + b_len] += bs
                right[idx:idx + b_len] += bs
        step += 1
        t_pos += beat / 2.0

    left, right = add_stereo_reverb(left, right, wet=0.30)
    left = lowpass_1pole(left, 3400.0)
    right = lowpass_1pole(right, 3400.0)
    return apply_fades(left, right)


def build_rainy_lofi(dur: float) -> tuple[np.ndarray, np.ndarray]:
    """Warm rainy-night lo-fi Rhodes + gentle stereo pink-noise rain bed (72 BPM, D minor / F major)."""
    n = int(np.ceil((dur + 0.5) * SR))
    rng = np.random.default_rng(505)
    # Generate true 1/f pink-noise rain bed in FFT domain
    freqs = np.fft.rfftfreq(n, d=1.0 / SR)
    pink_shape = 1.0 / np.maximum(freqs, 20.0) ** 0.55
    pink_shape[0] = 0.0
    rain_l = np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * pink_shape, n=n)
    rain_r = np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * pink_shape, n=n)
    rain_l = lowpass_1pole(highpass_fft(rain_l, 180.0), 2600.0)
    rain_r = lowpass_1pole(highpass_fft(rain_r, 180.0), 2600.0)
    rain_norm = max(float(np.max(np.abs(rain_l))), 1e-6)
    left = (rain_l / rain_norm) * 0.095
    right = (rain_r / rain_norm) * 0.095

    beat = 60.0 / 72.0
    bar_s = beat * 4.0
    chords = [
        [146.83, 220.00, 261.63, 329.63],  # Dm9
        [196.00, 246.94, 293.66, 349.23],  # G7
        [130.81, 196.00, 246.94, 293.66],  # Cmaj9
        [174.61, 220.00, 261.63, 329.63],  # Fmaj7
    ]
    bar = 0
    t_bar = 0.0
    while t_bar < dur:
        ch = chords[bar % len(chords)]
        start = int(t_bar * SR)
        clen = min(int((bar_s + 0.4) * SR), n - start)
        if clen > 0:
            tt = np.arange(clen) / SR
            env = np.minimum(1.0, tt / 0.06) * np.exp(-tt * 0.55)
            for ci, f in enumerate(ch):
                tone = (np.sin(2 * np.pi * f * tt) + 0.14 * np.sin(2 * np.pi * f * 2.0 * tt) * np.exp(-tt * 2.5)) * env * 0.09
                pan = 0.38 + 0.24 * (ci / max(1, len(ch) - 1))
                left[start:start + clen] += tone * (1.0 - pan)
                right[start:start + clen] += tone * pan
            # Soft warm sub bass on beat 1 & 3
            for b_off in (0.0, beat * 2.0):
                b_idx = int((t_bar + b_off) * SR)
                blen = min(int(beat * 1.8 * SR), n - b_idx)
                if blen > 0:
                    bt = np.arange(blen) / SR
                    sub = np.sin(2 * np.pi * (ch[0] / 2.0) * bt) * np.exp(-bt * 2.2) * 0.18
                    left[b_idx:b_idx + blen] += sub
                    right[b_idx:b_idx + blen] += sub
        # Soft gentle raindrop Rhodes bell notes
        for step_i in (1, 3, 6):
            n_idx = int((t_bar + step_i * (beat / 2.0)) * SR)
            nlen = min(int(1.1 * SR), n - n_idx)
            if nlen > 0:
                nt = np.arange(nlen) / SR
                nf = ch[(step_i + bar) % len(ch)] * 2.0
                bell = np.sin(2 * np.pi * nf * nt) * np.exp(-nt * 3.8) * 0.055
                left[n_idx:n_idx + nlen] += bell * (0.75 if step_i % 2 == 1 else 0.35)
                right[n_idx:n_idx + nlen] += bell * (0.35 if step_i % 2 == 1 else 0.75)
        bar += 1
        t_bar += bar_s

    left, right = add_stereo_reverb(left, right, wet=0.28)
    left = lowpass_1pole(left, 3000.0)
    right = lowpass_1pole(right, 3000.0)
    return apply_fades(left, right, fade_in=1.0, fade_out=1.8)


def build_predawn_clock(dur: float) -> tuple[np.ndarray, np.ndarray]:
    """Subtle rhythmic clockwork pulse + warm predawn Rhodes & morning swell (84 BPM, G major / E minor)."""
    n = int(np.ceil((dur + 0.5) * SR))
    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)
    beat = 60.0 / 84.0
    bar_s = beat * 4.0
    chords = [
        [164.81, 196.00, 246.94, 293.66],  # Em7
        [130.81, 196.00, 246.94, 329.63],  # Cmaj7
        [196.00, 246.94, 293.66, 369.99],  # Gmaj7
        [146.83, 220.00, 293.66, 369.99],  # Dadd9
    ]
    # Soft wooden clockwork tick-tock on every half-beat
    tick_t = 0.0
    tick_i = 0
    while tick_t < dur:
        idx = int(tick_t * SR)
        tlen = min(int(0.045 * SR), n - idx)
        if tlen > 0:
            tt = np.arange(tlen) / SR
            tf = 1480.0 if tick_i % 2 == 0 else 1180.0
            tk = np.sin(2 * np.pi * tf * tt) * np.exp(-tt * 95.0) * 0.045
            pan = 0.62 if tick_i % 2 == 0 else 0.38
            left[idx:idx + tlen] += tk * (1.0 - pan)
            right[idx:idx + tlen] += tk * pan
        tick_i += 1
        tick_t += beat / 2.0

    bar = 0
    t_bar = 0.0
    while t_bar < dur:
        ch = chords[bar % len(chords)]
        start = int(t_bar * SR)
        clen = min(int((bar_s + 0.35) * SR), n - start)
        if clen > 0:
            tt = np.arange(clen) / SR
            env = np.minimum(1.0, tt / 0.05) * np.exp(-tt * 0.58)
            for ci, f in enumerate(ch):
                tone = (np.sin(2 * np.pi * f * tt) + 0.16 * np.sin(2 * np.pi * f * 2.0 * tt) * np.exp(-tt * 2.8)) * env * 0.095
                pan = 0.35 + 0.30 * (ci / max(1, len(ch) - 1))
                left[start:start + clen] += tone * (1.0 - pan)
                right[start:start + clen] += tone * pan
            for b_off in (0.0, beat * 2.0):
                b_idx = int((t_bar + b_off) * SR)
                blen = min(int(beat * 1.6 * SR), n - b_idx)
                if blen > 0:
                    bt = np.arange(blen) / SR
                    sub = np.sin(2 * np.pi * (ch[0] / 2.0) * bt) * np.exp(-bt * 2.4) * 0.19
                    left[b_idx:b_idx + blen] += sub
                    right[b_idx:b_idx + blen] += sub
        # Bright hopeful dawn kalimba-bell arpeggio
        for step_i in (0, 2, 5, 7):
            n_idx = int((t_bar + step_i * (beat / 2.0)) * SR)
            nlen = min(int(0.85 * SR), n - n_idx)
            if nlen > 0:
                nt = np.arange(nlen) / SR
                nf = ch[(step_i + bar) % len(ch)] * 2.0
                bell = (np.sin(2 * np.pi * nf * nt) + 0.12 * np.sin(2 * np.pi * nf * 3.0 * nt) * np.exp(-nt * 12.0)) * np.exp(-nt * 4.2) * 0.06
                left[n_idx:n_idx + nlen] += bell * (0.70 if step_i % 2 == 0 else 0.35)
                right[n_idx:n_idx + nlen] += bell * (0.35 if step_i % 2 == 0 else 0.70)
        bar += 1
        t_bar += bar_s

    left, right = add_stereo_reverb(left, right, wet=0.25)
    left = lowpass_1pole(left, 3400.0)
    right = lowpass_1pole(right, 3400.0)
    return apply_fades(left, right, fade_in=0.9, fade_out=1.6)


MOODS = {
    "cozy-night": (build_cozy_night, "Warm lo-fi Rhodes chords + soft bass (76 BPM) — sleep & cozy stories"),
    "curious-science": (build_curious_science, "Warm marimba + soft bass (96 BPM) — playful science explainers"),
    "space-ambient": (build_space_ambient, "Dreamy cosmic pad + star-bell arpeggio (68 BPM) — Mars / space"),
    "mystery-chill": (build_mystery_chill, "Late-night minor pluck groove (88 BPM) — insomnia / curiosity hooks"),
    "rainy-lofi": (build_rainy_lofi, "Rainy-night lo-fi Rhodes + gentle pink-noise rain bed (72 BPM) — rain & fan sleep"),
    "predawn-clock": (build_predawn_clock, "Soft clockwork pulse + warm dawn Rhodes (84 BPM) — waking before alarm"),
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate royalty-free procedural BGM tracks by mood")
    parser.add_argument("--list", action="store_true", help="List available mood presets")
    parser.add_argument("--mood", choices=sorted(MOODS.keys()), default="cozy-night")
    parser.add_argument("--duration", type=float, default=76.0, help="Track duration in seconds")
    parser.add_argument("--out", help="Output WAV path (default: public/assets/bgm/bgm_<mood>.wav)")
    args = parser.parse_args()

    if args.list:
        for k, (_, desc) in MOODS.items():
            print(f"  {k:18s} {desc}")
        return

    fn, desc = MOODS[args.mood]
    out_path = Path(args.out) if args.out else DEFAULT_OUT_DIR / f"bgm_{args.mood.replace('-', '_')}.wav"
    print(f"Synthesizing BGM [{args.mood}] ({args.duration:.1f}s): {desc} ...")
    l, r = fn(args.duration)
    save_stereo_wav(out_path, l, r)
    print(f"OK -> {out_path} ({out_path.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()

import librosa
import numpy as np

PITCH_CLASSES = ["C","C#","D","D#","E","F","F#","G","G#","A","A#","B"]

def _major_template(root: int):
    tpl = np.zeros(12)
    tpl[root] = 1
    tpl[(root + 4) % 12] = 1
    tpl[(root + 7) % 12] = 1
    return tpl

def _minor_template(root: int):
    tpl = np.zeros(12)
    tpl[root] = 1
    tpl[(root + 3) % 12] = 1
    tpl[(root + 7) % 12] = 1
    return tpl

CHORDS = []
TEMPLATES = []
for r in range(12):
    CHORDS.append(f"{PITCH_CLASSES[r]}:maj")
    TEMPLATES.append(_major_template(r))
    CHORDS.append(f"{PITCH_CLASSES[r]}:min")
    TEMPLATES.append(_minor_template(r))
TEMPLATES = np.array(TEMPLATES)  # (24,12)

def _cosine_sim(a, b, eps=1e-9):
    a = a / (np.linalg.norm(a) + eps)
    b = b / (np.linalg.norm(b) + eps)
    return float(np.dot(a, b))

def _pick_chord(chroma_vec: np.ndarray) -> str:
    scores = [ _cosine_sim(chroma_vec, TEMPLATES[i]) for i in range(len(CHORDS)) ]
    return CHORDS[int(np.argmax(scores))]

def _smooth_labels(labels, min_run=2):
    # Merge very short runs into neighbors (simple smoothing)
    if not labels:
        return labels
    out = labels[:]
    i = 0
    while i < len(out):
        j = i
        while j < len(out) and out[j] == out[i]:
            j += 1
        run_len = j - i
        if run_len < min_run:
            left = out[i-1] if i-1 >= 0 else None
            right = out[j] if j < len(out) else None
            replacement = left if left is not None else right
            if replacement is not None:
                for k in range(i, j):
                    out[k] = replacement
        i = j
    return out

def analyze_chords_key_bpm(wav_path: str):
    y, sr = librosa.load(wav_path, sr=22050, mono=True)

    tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
    beat_times = librosa.frames_to_time(beats, sr=sr).tolist()

    # chroma
    chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
    # map each beat to a chroma summary between beats
    beat_frames = beats.tolist()
    if len(beat_frames) < 2:
        # fallback to fixed windows
        hop = 512
        frames = chroma.shape[1]
        beat_frames = list(range(0, frames, 32))
        beat_times = librosa.frames_to_time(beat_frames, sr=sr, hop_length=512).tolist()

    labels = []
    spans = []
    for i in range(len(beat_frames) - 1):
        a = beat_frames[i]
        b = beat_frames[i + 1]
        seg = chroma[:, a:b]
        if seg.size == 0:
            continue
        v = np.mean(seg, axis=1)
        labels.append(_pick_chord(v))
        spans.append((float(beat_times[i]), float(beat_times[i+1])))

    labels = _smooth_labels(labels, min_run=2)

    # key estimate: average chroma, compare to major/minor key profiles (Krumhansl style)
    avg_chroma = np.mean(chroma, axis=1)
    major_profile = np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88])
    minor_profile = np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])

    def rotate(v, n): return np.roll(v, n)

    best = ("C major", -1e9)
    for r in range(12):
        maj = _cosine_sim(avg_chroma, rotate(major_profile, r))
        minr = _cosine_sim(avg_chroma, rotate(minor_profile, r))
        if maj > best[1]:
            best = (f"{PITCH_CLASSES[r]} major", maj)
        if minr > best[1]:
            best = (f"{PITCH_CLASSES[r]} minor", minr)

    chords = []
    for (t0, t1), lab in zip(spans, labels):
        chords.append({"start": t0, "end": t1, "label": lab})

    return {
        "bpm": float(tempo),
        "key": best[0],
        "beats": beat_times,
        "chords": chords,
    }

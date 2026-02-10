import soundfile as sf
import librosa
import numpy as np

async def save_upload_to_wav(upload_file, out_wav_path: str, target_sr: int = 22050):
    data = await upload_file.read()

    # soundfile can read from bytes via an in-memory buffer
    import io
    buf = io.BytesIO(data)

    y, sr = sf.read(buf, always_2d=False)
    if y.ndim > 1:
        y = np.mean(y, axis=1)

    if sr != target_sr:
        y = librosa.resample(y.astype(np.float32), orig_sr=sr, target_sr=target_sr)
        sr = target_sr

    # mild normalization
    peak = np.max(np.abs(y)) if len(y) else 1.0
    if peak > 0:
        y = (y / peak) * 0.95

    sf.write(out_wav_path, y, sr)

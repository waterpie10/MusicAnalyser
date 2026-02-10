import os
import tempfile
from typing import Optional

def transcribe_melody_to_midi(wav_path: str, output_dir: Optional[str] = None) -> str:
    from basic_pitch.inference import predict_and_save
    from basic_pitch import ICASSP_2022_MODEL_PATH

    out_dir = output_dir or tempfile.mkdtemp(prefix="basic_pitch_")

    predict_and_save(
        audio_path_list=[wav_path],
        output_directory=out_dir,
        model_or_model_path=ICASSP_2022_MODEL_PATH,
        save_midi=True,
        sonify_midi=False,
        save_model_outputs=False,
        save_notes=False,
    )

    mids = [f for f in os.listdir(out_dir) if f.endswith(".mid")]
    if not mids:
        raise RuntimeError("No MIDI produced by basic-pitch")

    # basic-pitch usually produces one midi per file, take the first
    return os.path.join(out_dir, mids[0])

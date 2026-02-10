import React, { useEffect, useRef } from "react";
import WaveSurfer from "wavesurfer.js";

export default function Waveform({ audioUrl }: { audioUrl: string }) {
  const ref = useRef<HTMLDivElement | null>(null);
  const ws = useRef<WaveSurfer | null>(null);

  useEffect(() => {
    if (!ref.current) return;
    ws.current?.destroy();

    ws.current = WaveSurfer.create({
      container: ref.current,
      waveColor: "#999",
      progressColor: "#333",
      height: 120,
      normalize: true,
    });

    ws.current.load(audioUrl);

    return () => ws.current?.destroy();
  }, [audioUrl]);

  return (
    <div>
      <div ref={ref} />
      <div style={{ marginTop: 8, display: "flex", gap: 8 }}>
        <button onClick={() => ws.current?.playPause()}>Play/Pause</button>
        <button onClick={() => ws.current?.stop()}>Stop</button>
      </div>
    </div>
  );
}

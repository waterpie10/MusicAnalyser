import React, { useMemo, useState } from "react";
import { postAnalyze, postTranscribe } from "./api";
import Waveform from "./components/Waveform";
import ChordTrack from "./components/ChordTrack";

type Chord = { start: number; end: number; label: string };

export default function App() {
  const [file, setFile] = useState<File | null>(null);
  const [audioUrl, setAudioUrl] = useState<string | null>(null);
  const [result, setResult] = useState<any>(null);
  const [busy, setBusy] = useState<string | null>(null);
  const [err, setErr] = useState<string | null>(null);

  const chords: Chord[] = useMemo(() => result?.chords ?? [], [result]);

  async function onAnalyze() {
    if (!file) return;
    setErr(null);
    setBusy("Analyzing (BPM, key, chords)...");
    try {
      const json = await postAnalyze(file);
      setResult(json);
    } catch (e: any) {
      setErr(e?.message ?? String(e));
    } finally {
      setBusy(null);
    }
  }

  async function onTranscribe() {
    if (!file) return;
    setErr(null);
    setBusy("Transcribing melody to MIDI...");
    try {
      const blob = await postTranscribe(file);
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "melody.mid";
      a.click();
      URL.revokeObjectURL(url);
    } catch (e: any) {
      setErr(e?.message ?? String(e));
    } finally {
      setBusy(null);
    }
  }

  return (
    <div style={{ fontFamily: "system-ui", padding: 16, maxWidth: 1000, margin: "0 auto" }}>
      <h2>Music Analyzer</h2>

      <input
        type="file"
        accept="audio/*"
        onChange={(e) => {
          const f = e.target.files?.[0] ?? null;
          setFile(f);
          setResult(null);
          setErr(null);
          if (f) {
            const url = URL.createObjectURL(f);
            setAudioUrl(url);
          } else {
            setAudioUrl(null);
          }
        }}
      />

      <div style={{ display: "flex", gap: 12, marginTop: 12 }}>
        <button disabled={!file || !!busy} onClick={onAnalyze}>Analyze</button>
        <button disabled={!file || !!busy} onClick={onTranscribe}>Transcribe melody (MIDI)</button>
      </div>

      {busy && <p style={{ marginTop: 10 }}>{busy}</p>}
      {err && <p style={{ marginTop: 10, color: "crimson" }}>{err}</p>}

      {audioUrl && (
        <div style={{ marginTop: 18 }}>
          <Waveform audioUrl={audioUrl} />
          {result && (
            <>
              <p><b>BPM:</b> {result.bpm?.toFixed?.(1) ?? result.bpm} &nbsp; <b>Key:</b> {result.key}</p>
              <ChordTrack chords={chords} />
            </>
          )}
        </div>
      )}
    </div>
  );
}

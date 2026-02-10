import React from "react";

type Chord = { start: number; end: number; label: string };

export default function ChordTrack({ chords }: { chords: Chord[] }) {
  return (
    <div style={{ marginTop: 12 }}>
      <h4>Chords</h4>
      <div style={{ display: "grid", gridTemplateColumns: "120px 1fr", gap: 6 }}>
        {chords.slice(0, 80).map((c, i) => (
          <React.Fragment key={i}>
            <div style={{ opacity: 0.8 }}>
              {c.start.toFixed(2)}s to {c.end.toFixed(2)}s
            </div>
            <div><b>{c.label}</b></div>
          </React.Fragment>
        ))}
      </div>
      {chords.length > 80 && <p style={{ opacity: 0.7 }}>Showing first 80 chord segments.</p>}
    </div>
  );
}

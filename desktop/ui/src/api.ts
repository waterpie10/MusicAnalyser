export async function postAnalyze(file: File) {
  const fd = new FormData();
  fd.append("file", file);
  const res = await fetch("http://127.0.0.1:8008/analyze", { method: "POST", body: fd });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function postTranscribe(file: File) {
  const fd = new FormData();
  fd.append("file", file);
  const res = await fetch("http://127.0.0.1:8008/transcribe_melody", { method: "POST", body: fd });
  if (!res.ok) throw new Error(await res.text());
  return await res.blob();
}

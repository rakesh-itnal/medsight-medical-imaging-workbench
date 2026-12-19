import { useEffect, useMemo, useState } from 'react';
import { api } from './api';
import type { Plane, VolumeMetadata } from './types';

const PLANE_AXIS: Record<Plane, number> = { sagittal: 0, coronal: 1, axial: 2 };

export default function App() {
  const [volumes, setVolumes] = useState<VolumeMetadata[]>([]);
  const [active, setActive] = useState<VolumeMetadata | null>(null);
  const [plane, setPlane] = useState<Plane>('axial');
  const [sliceIndex, setSliceIndex] = useState(0);
  const [channel, setChannel] = useState(0);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [refreshToken, setRefreshToken] = useState(0);

  useEffect(() => {
    api.listVolumes()
      .then((result) => {
        setVolumes(result.items);
        if (result.items.length > 0) setActive((current) => current ?? result.items[0]);
      })
      .catch((reason: unknown) => setError(reason instanceof Error ? reason.message : 'Could not load volumes'));
  }, [refreshToken]);

  const maxSlice = active ? Math.max(0, active.shape[PLANE_AXIS[plane]] - 1) : 0;
  const sliceUrl = useMemo(
    () => active ? api.sliceUrl(active.volume_id, plane, sliceIndex, channel) : '',
    [active, plane, sliceIndex, channel],
  );

  async function handleUpload(file?: File) {
    if (!file) return;
    setBusy(true);
    setError(null);
    try {
      const result = await api.uploadVolume(file);
      setVolumes((current) => [result, ...current]);
      setActive(result);
      setPlane('axial');
      setSliceIndex(Math.floor(result.shape[2] / 2));
      setChannel(0);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Upload failed');
    } finally {
      setBusy(false);
    }
  }

  async function handleDelete() {
    if (!active) return;
    const confirmed = window.confirm('Delete this locally stored research volume?');
    if (!confirmed) return;
    try {
      await api.deleteVolume(active.volume_id);
      const remaining = volumes.filter((item) => item.volume_id !== active.volume_id);
      setVolumes(remaining);
      setActive(remaining[0] ?? null);
      setSliceIndex(0);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Could not delete volume');
    }
  }

  return (
    <main className="app-shell">
      <header className="topbar">
        <div className="brand-mark">M</div>
        <div className="brand-copy"><strong>MedSight</strong><span>IMAGING RESEARCH WORKBENCH</span></div>
        <div className="topbar-right"><span className="status-dot" /> LOCAL WORKSPACE</div>
      </header>

      <section className="hero">
        <div>
          <p className="eyebrow">RESEARCH ENVIRONMENT / 3D VOLUME EXPLORER</p>
          <h1>See the volume.<br /><em>Understand the data.</em></h1>
          <p className="hero-copy">A local-first workspace for medical imaging experiments, spatial inspection, and segmentation research.</p>
        </div>
        <label className={`upload-card ${busy ? 'disabled' : ''}`}>
          <input
            type="file"
            accept=".nii,.nii.gz,application/octet-stream"
            disabled={busy}
            onChange={(event) => { void handleUpload(event.target.files?.[0]); event.currentTarget.value = ''; }}
          />
          <span className="upload-icon">＋</span>
          <strong>{busy ? 'Processing volume…' : 'Import NIfTI volume'}</strong>
          <small>Drop-in research data · .nii / .nii.gz</small>
        </label>
      </section>

      {error && <div className="error-banner" role="alert">{error}</div>}

      <section className="workspace">
        <aside className="sidebar">
          <div className="section-heading"><span>WORKSPACE</span><span className="count-pill">{volumes.length.toString().padStart(2, '0')}</span></div>
          <div className="case-list">
            {volumes.length === 0 ? (
              <div className="empty-state"><span>◈</span><strong>No volumes yet</strong><small>Import a NIfTI file to begin exploring.</small></div>
            ) : volumes.map((volume) => (
              <button
                type="button"
                key={volume.volume_id}
                className={`case-item ${active?.volume_id === volume.volume_id ? 'selected' : ''}`}
                onClick={() => { setActive(volume); setPlane('axial'); setSliceIndex(Math.floor(volume.shape[2] / 2)); setChannel(0); }}
              >
                <span className="case-glyph">▧</span>
                <span className="case-text"><strong>{volume.display_name}</strong><small>{volume.shape.slice(0, 3).join(' × ')}</small></span>
                <span className="case-arrow">↗</span>
              </button>
            ))}
          </div>
          <div className="sidebar-foot"><span className="privacy-lock">◇</span><span>LOCAL STORAGE<br /><b>Files remain on this machine</b></span></div>
        </aside>

        <section className="viewer-panel">
          <div className="viewer-header">
            <div><p className="eyebrow">VOLUME VIEWER</p><h2>{active?.display_name ?? 'Awaiting volume'}</h2></div>
            {active && <button type="button" className="text-button danger" onClick={() => void handleDelete()}>Delete volume</button>}
          </div>
          {active ? (
            <>
              <div className="viewer-controls">
                <div className="plane-tabs" role="group" aria-label="Imaging plane">
                  {(['axial', 'coronal', 'sagittal'] as Plane[]).map((item) => (
                    <button type="button" key={item} className={plane === item ? 'active' : ''} onClick={() => { setPlane(item); setSliceIndex(Math.floor(active.shape[PLANE_AXIS[item]] / 2)); }}>{item}</button>
                  ))}
                </div>
                {active.channels > 1 && <label className="channel-select">CHANNEL <select value={channel} onChange={(event) => setChannel(Number(event.target.value))}>{Array.from({ length: active.channels }, (_, index) => <option key={index} value={index}>Channel {index + 1}</option>)}</select></label>}
              </div>
              <div className="image-stage">
                <div className="stage-label top-left">{plane.toUpperCase()} · {sliceIndex + 1}/{maxSlice + 1}</div>
                <div className="stage-label top-right">{active.spacing_mm.map((v) => `${v.toFixed(2)} mm`).join(' / ')}</div>
                <img src={sliceUrl} alt={`${plane} slice ${sliceIndex + 1} of ${active.display_name}`} />
                <div className="stage-label bottom-left">RANGE {active.intensity_min.toFixed(2)} — {active.intensity_max.toFixed(2)}</div>
                <div className="crosshair-h" /><div className="crosshair-v" />
              </div>
              <div className="slice-control">
                <div className="slice-label"><span>SLICE POSITION</span><strong>{String(sliceIndex + 1).padStart(3, '0')} <small>/ {maxSlice + 1}</small></strong></div>
                <input aria-label="Slice position" type="range" min={0} max={maxSlice} value={sliceIndex} onChange={(event) => setSliceIndex(Number(event.target.value))} />
              </div>
              <div className="metadata-grid">
                <Metric label="DIMENSIONS" value={active.shape.join(' × ')} />
                <Metric label="VOXEL SPACING" value={active.spacing_mm.map((v) => v.toFixed(2)).join(' × ')} unit="mm" />
                <Metric label="ORIENTATION" value={active.orientation.join(' · ')} />
                <Metric label="CHANNELS" value={String(active.channels).padStart(2, '0')} />
              </div>
            </>
          ) : (
            <div className="viewer-empty"><div className="scan-symbol">◉</div><h3>Your imaging canvas is ready</h3><p>Import a NIfTI volume to inspect orthogonal planes and spatial metadata.</p></div>
          )}
        </section>

        <aside className="info-panel">
          <div className="section-heading">DATA INSPECTOR</div>
          {active ? <>
            <div className="info-block"><span className="info-label">VOLUME IDENTIFIER</span><code>{active.volume_id}</code></div>
            <div className="info-block"><span className="info-label">CREATED</span><strong>{new Date(active.created_at).toLocaleString()}</strong></div>
            <div className="info-block"><span className="info-label">VOXEL COUNT</span><strong>{active.voxel_count.toLocaleString()}</strong></div>
            <div className="info-block"><span className="info-label">INTENSITY RANGE</span><strong>{active.intensity_min.toFixed(3)} to {active.intensity_max.toFixed(3)}</strong></div>
            <div className="info-note"><strong>Research data only</strong><p>Technical metadata is displayed for inspection. No diagnosis or clinical recommendation is generated.</p></div>
          </> : <div className="inspector-empty">Volume details will appear here after import.</div>}
        </aside>
      </section>

      <footer className="disclaimer"><span>RESEARCH PROTOTYPE</span><span>NOT FOR DIAGNOSIS · NOT FOR CLINICAL DECISION-MAKING</span><span>MEDSIGHT 0.1.0</span></footer>
    </main>
  );
}

function Metric({ label, value, unit }: { label: string; value: string; unit?: string }) {
  return <div className="metric"><span>{label}</span><strong>{value}{unit && <small> {unit}</small>}</strong></div>;
}

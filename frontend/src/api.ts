import type { Plane, VolumeListResponse, VolumeMetadata } from './types';

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? '/api/v1';

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, init);
  if (!response.ok) {
    const body = await response.json().catch(() => ({ detail: response.statusText }));
    throw new Error(typeof body.detail === 'string' ? body.detail : `Request failed (${response.status})`);
  }
  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}

export const api = {
  listVolumes: () => request<VolumeListResponse>('/volumes'),
  getVolume: (id: string) => request<VolumeMetadata>(`/volumes/${encodeURIComponent(id)}`),
  uploadVolume: (file: File) => {
    const body = new FormData();
    body.append('file', file);
    return request<VolumeMetadata>('/volumes', { method: 'POST', body });
  },
  deleteVolume: (id: string) => request<void>(`/volumes/${encodeURIComponent(id)}`, { method: 'DELETE' }),
  sliceUrl: (id: string, plane: Plane, index: number, channel: number) =>
    `${API_BASE}/volumes/${encodeURIComponent(id)}/slices/${plane}/${index}.png?channel=${channel}`,
};

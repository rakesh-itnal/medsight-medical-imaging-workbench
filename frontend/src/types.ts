export type Plane = 'axial' | 'coronal' | 'sagittal';

export interface VolumeMetadata {
  volume_id: string;
  display_name: string;
  created_at: string;
  shape: number[];
  spacing_mm: number[];
  orientation: string[];
  channels: number;
  intensity_min: number;
  intensity_max: number;
  voxel_count: number;
}

export interface VolumeListResponse {
  items: VolumeMetadata[];
  total: number;
}

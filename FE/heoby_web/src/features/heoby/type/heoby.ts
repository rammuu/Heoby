export interface HeobyType {
  id: number;
  master: string;
  name: string;
  status: "NORMAL" | "WARNING" | "CRITICAL";
  temperature: number;
  humidity: number;
  camera: boolean;
  heatDetection: boolean;
  voice: boolean;
  battery: number;
  updatedAt: Date;
  latitude: number;
  longitude: number;
}

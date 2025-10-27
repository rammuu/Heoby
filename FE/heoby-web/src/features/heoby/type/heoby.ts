export interface HeobyType {
  id: number;
  master: string;
  name: string;
  status: "NORMAL" | "WARNING" | "CRITICAL";
  location: number;
  temperature: number;
  humidity: number;
  camera: boolean;
  heatDetection: boolean;
  voice: boolean;
  battery: number;
}

import { create } from "zustand";
import type { HeobyType } from "../features/heoby/type/heoby";

interface HeobyStore {
  selectedHeoby: HeobyType | null;
  setSelectedHeoby: (heoby: HeobyType) => void;
  clearSelectedHeoby: () => void;
}

export const useHeobyStore = create<HeobyStore>((set) => ({
  selectedHeoby: null,
  setSelectedHeoby: (heoby) => set({ selectedHeoby: heoby }),
  clearSelectedHeoby: () => set({ selectedHeoby: null }),
}));

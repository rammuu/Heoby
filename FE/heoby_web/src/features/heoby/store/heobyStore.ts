import { create } from "zustand";
import type { Heoby, HeobyList } from "../type/domain/heoby.domain";

interface HeobyStore {
  heobyList: HeobyList | null;
  selectedHeoby: Heoby | null;
  setHeobyList: (list: HeobyList) => void;
  setSelectedHeoby: (heoby: Heoby) => void;
  clearSelectedHeoby: () => void;
}

export const useHeobyStore = create<HeobyStore>((set) => ({
  heobyList: null,
  selectedHeoby: null,

  setHeobyList: (list: HeobyList) => set({ heobyList: list }),
  setSelectedHeoby: (heoby: Heoby) => set({ selectedHeoby: heoby }),
  clearSelectedHeoby: () => set({ selectedHeoby: null }),
}));

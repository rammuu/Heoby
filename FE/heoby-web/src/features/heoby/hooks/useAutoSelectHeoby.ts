import { useEffect } from "react";
import { useHeobyStore } from "../../../store/heobyStore";
import { useHeobyList } from "./useHeoby";

/**
 * 허수아비 목록이 로드되면 첫 번째 허수아비를 자동으로 선택하는 훅
 */
export const useAutoSelectHeoby = () => {
  const { data: heobyList } = useHeobyList();
  const { selectedHeoby, setSelectedHeoby } = useHeobyStore();

  useEffect(() => {
    // 허수아비 리스트가 있고, 아직 선택된 허수아비가 없으면 첫 번째를 선택
    if (heobyList && heobyList.length > 0 && !selectedHeoby) {
      setSelectedHeoby(heobyList[0]);
    }
  }, [heobyList, selectedHeoby, setSelectedHeoby]);
};

import { useHeobyStore } from "@/features/heoby/store/heobyStore";
import { useQuery } from "@tanstack/react-query";
import { useEffect } from "react";
import { getHeobyList } from "../api/heobyApi";
import { HeobyListMapper, type HeobyListDto } from "../type/dto/heoby.dto";

export const HEOBY_KEYS = {
  type: ["heoby"] as const,
  list: () => [...HEOBY_KEYS.type, "list"] as const,
};

export const useHeobyList = () => {
  const setHeobyList = useHeobyStore((state) => state.setHeobyList);

  const query = useQuery<HeobyListDto, Error>({
    queryKey: HEOBY_KEYS.list(),
    queryFn: getHeobyList,
  });

  useEffect(() => {
    if (query.isSuccess && query.data) {
      console.log("📦 Heoby API response:", query.data);
      const mappedData = HeobyListMapper.formDto(query.data);
      console.log("🔄 Mapped heoby data:", mappedData);
      setHeobyList(mappedData);
      console.log("✅ Heoby list set to store");
    }
  }, [query.isSuccess, query.data, setHeobyList]);

  return query;
};

export const useAutoSelectHeoby = () => {
  const heobyList = useHeobyStore((state) => state.heobyList);
  const selectedHeoby = useHeobyStore((state) => state.selectedHeoby);
  const setSelectedHeoby = useHeobyStore((state) => state.setSelectedHeoby);

  useEffect(() => {
    if (!heobyList || selectedHeoby) return;
    const first = heobyList.my[0] ?? heobyList.other[0];
    if (first) setSelectedHeoby(first);
  }, [heobyList, selectedHeoby, setSelectedHeoby]);
};

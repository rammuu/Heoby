import { useGetTotalWorkers } from "@/features/cctv/hooks/useCctv";
import { BaseBox } from "@/shared/components/Box/BaseBox";

export function WorkingSummary() {
  const { data, isLoading, error } = useGetTotalWorkers();

  if (isLoading) return <div>로딩 중...</div>;
  if (error) return <div>에러 발생: {error.message}</div>;

  return (
    <BaseBox title="작업 중">
      <div className="text-center text-4xl font-bold text-[#000000] m-3 px-3">
        {data ?? "0"} 명
      </div>
    </BaseBox>
  );
}

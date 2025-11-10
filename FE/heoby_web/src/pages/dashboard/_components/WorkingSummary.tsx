import { useGetTotalWorkers } from "@/features/cctv/hooks/useCctv";
import { BaseBox } from "@/shared/components/Box/BaseBox";

export function WorkingSummary() {
  const { data, isLoading, error } = useGetTotalWorkers();

  if (isLoading) {
    return (
      <BaseBox
        title="작업 중"
        className="h-full w-full md:max-w-none"
        contentClassName="items-center justify-center"
        contentPadding={24}
      >
        <p className="text-sm text-gray-500">로딩 중...</p>
      </BaseBox>
    );
  }

  if (error) {
    return (
      <BaseBox
        title="작업 중"
        className="h-full w-full md:max-w-none"
        contentClassName="items-center justify-center"
        contentPadding={24}
      >
        <p className="text-sm text-red-500">
          에러 발생: {error.message ?? "잠시 후 다시 시도해주세요."}
        </p>
      </BaseBox>
    );
  }

  return (
    <BaseBox
      title="작업 중"
      className="h-full w-full md:max-w-none"
      contentClassName="items-center justify-center"
      contentPadding={24}
    >
      <div className="flex w-full flex-col items-center gap-2 py-4">
        <div className="text-4xl text-blue-600 font-bold text-[#2B2622]">
          {data ?? "0"}
        </div>
      </div>
    </BaseBox>
  );
}

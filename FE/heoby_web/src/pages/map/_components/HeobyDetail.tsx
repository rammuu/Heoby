import { useHeobyStore } from "@/features/heoby/store/heobyStore";
import { BaseBox } from "@/shared/components/Box/BaseBox";

/* ───────────────── components ───────────────── */

function Badge({
  intent,
  children,
}: {
  intent: "green" | "amber" | "red";
  children: React.ReactNode;
}) {
  const tone = {
    green: "bg-green-50 text-green-700 border-green-200",
    amber: "bg-amber-50 text-amber-700 border-amber-200",
    red: "bg-red-50 text-red-700 border-red-200",
  }[intent];
  const dot = {
    green: "bg-green-500",
    amber: "bg-amber-500",
    red: "bg-red-500",
  }[intent];

  return (
    <span
      className={`inline-flex items-center gap-2 rounded-full border px-3 py-1 text-sm font-medium ${tone}`}
    >
      <span className={`h-2 w-2 rounded-full ${dot}`} />
      {children}
    </span>
  );
}

function Stat({ label, value }: { label: string; value: React.ReactNode }) {
  return (
    <div className="rounded-xl bg-gray-50 px-3 py-2">
      <dt className="text-[11px] text-gray-500">{label}</dt>
      <dd className="mt-0.5 font-medium text-gray-900">{value}</dd>
    </div>
  );
}

function Meter({ value, suffix = "%" }: { value: number; suffix?: string }) {
  const pct = Math.max(0, Math.min(100, value));
  const color =
    pct >= 60 ? "bg-green-500" : pct >= 30 ? "bg-amber-500" : "bg-red-500";
  return (
    <div>
      <div className="flex items-baseline justify-between">
        <span className="text-[11px] text-gray-500">배터리</span>
        <span className="text-sm font-semibold text-gray-900">
          {pct}
          {suffix}
        </span>
      </div>
      <div className="mt-1 h-2 w-full rounded-full bg-gray-200">
        <div
          className={`h-2 rounded-full ${color}`}
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  );
}

function Chip({
  label,
  active,
  icon,
}: {
  label: string;
  active: boolean;
  icon: string;
}) {
  return (
    <span
      className={`inline-flex items-center gap-1 rounded-full border px-2.5 py-1 text-xs font-medium
      ${
        active
          ? "border-green-200 bg-green-50 text-green-700"
          : "border-gray-200 bg-gray-50 text-gray-400"
      }`}
    >
      <span className="text-sm leading-none">{icon}</span>
      {label} {active ? "ON" : "OFF"}
    </span>
  );
}

/* ───────────────── main ───────────────── */

export function HeobyDetail() {
  const { selectedHeoby } = useHeobyStore();

  if (!selectedHeoby) {
    return (
      <BaseBox title="선택된 허비 정보">
        <div className="p-8 text-center text-sm text-gray-500">
          선택된 허비가 없습니다.
        </div>
      </BaseBox>
    );
  }

  const statusIntent =
    status === "NORMAL" ? "green" : status === "WARNING" ? "amber" : "red";

  return (
    <BaseBox title="허비 상세 정보">
      <div className="p-5 space-y-5 text-gray-800">
        {/* 헤더: 이름 + 상태 */}
        <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
          <h3 className="text-2xl font-bold tracking-tight">
            {selectedHeoby.name}
          </h3>
          <Badge intent={statusIntent}>
            {status === "NORMAL"
              ? "정상"
              : status === "WARNING"
              ? "주의"
              : "긴급"}
          </Badge>
        </div>

        {/* 핵심 지표 */}
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
          <Stat
            label="ID"
            value={<span className="font-mono">{selectedHeoby.uuid}</span>}
          />
          <Stat label="주인" value={selectedHeoby.owner_name} />
          <Stat label="온도" value={`${selectedHeoby.temperature}°C`} />
          <Stat label="습도" value={`${selectedHeoby.humidity}%`} />
          <Stat
            label="업데이트"
            value={new Date(selectedHeoby.updated_at).toLocaleString("ko-KR")}
          />
          <Meter value={selectedHeoby.battery ?? 40} />
        </div>

        {/* 기능 상태 */}
        <div>
          <h4 className="mb-2 text-sm font-medium text-gray-600">기능 상태</h4>
          <div className="flex flex-wrap gap-2">
            <Chip
              label="카메라"
              icon="🎥"
              active={selectedHeoby.camera ?? false}
            />
            <Chip
              label="열감지"
              icon="🔥"
              active={selectedHeoby.heatDetection ?? false}
            />
            <Chip
              label="음성안내"
              icon="🔊"
              active={selectedHeoby.voice ?? false}
            />
          </div>
        </div>

        {/* 위치 */}
        <div className="border-t pt-4">
          <h4 className="mb-2 text-sm font-medium text-gray-600">위치</h4>
          <div className="grid grid-cols-2 gap-3 text-sm text-gray-700">
            <div>
              <span className="text-[11px] text-gray-500">위도</span>
              <div className="font-mono">
                {selectedHeoby.location.lat.toFixed(6)}
              </div>
            </div>
            <div>
              <span className="text-[11px] text-gray-500">경도</span>
              <div className="font-mono">
                {selectedHeoby.location.lon.toFixed(6)}
              </div>
            </div>
          </div>
        </div>
      </div>
    </BaseBox>
  );
}

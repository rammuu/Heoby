import Map from "@/pages/map/_components/Map";

export function MapTable() {
  const round = "rounded-3xl";

  return (
    <div
      className={`${round} relative hidden h-full w-full overflow-hidden bg-amber-50 shadow-md lg:block`}
    >
      <Map className={`${round} h-full w-full`} />
    </div>
  );
}

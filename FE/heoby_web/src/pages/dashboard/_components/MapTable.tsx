import Map from "@/features/map/components/Map";

export function MapTable() {
  const round = "rounded-3xl";

  return (
    <div
      className={`${round} bg-amber-50 shadow-md aspect-square relative hidden md:block`}
    >
      <Map className={`${round}`} />
    </div>
  );
}

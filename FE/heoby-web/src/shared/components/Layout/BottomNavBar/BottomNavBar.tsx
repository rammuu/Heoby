import { Bell, House, MapPin, Settings } from "lucide-react";
export function BottomNavBar() {
  return (
    <div className="lg:hidden fixed bottom-0 left-0 right-0 h-14 bg-sidebar w-full flex items-center justify-around px-4 z-1000">
      <button className="flex items-center justify-center p-2  rounded-lg transition-colors">
        <House className="w-6 h-6 text-white" />
      </button>
      <button className="flex items-center justify-center p-2  rounded-lg transition-colors">
        <MapPin className="w-6 h-6 text-white" />
      </button>
      <button className="flex items-center justify-center p-2  rounded-lg transition-colors">
        <Bell className="w-6 h-6 text-white" />
      </button>
      <button className="flex items-center justify-center p-2  rounded-lg transition-colors">
        <Settings className="w-6 h-6 text-white" />
      </button>
    </div>
  );
}

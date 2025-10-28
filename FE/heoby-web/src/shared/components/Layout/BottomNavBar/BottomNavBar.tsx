import { Bell, Cctv, House, MapPin } from "lucide-react";
import { Link } from "react-router-dom";
export function BottomNavBar() {
  return (
    <div className="lg:hidden fixed bottom-0 left-0 right-0 h-18 bg-sidebar w-full flex items-center justify-around px-4 z-1000">
      <Link to="/">
        <button className="flex flex-col items-center justify-center p-4 rounded-lg transition-colors active:bg-white/10">
          <House className="w-6 h-6 text-white" />
          <div className="text-white">홈</div>
        </button>
      </Link>
      <Link to="/map">
        <button className="flex flex-col  items-center justify-center p-4 rounded-lg transition-colors active:bg-white/10">
          <MapPin className="w-6 h-6 text-white" />
          <div className="text-white">지도</div>
        </button>
      </Link>
      <Link to="/noti">
        <button className="flex flex-col  items-center justify-center p-4 rounded-lg transition-colors active:bg-white/10">
          <Bell className="w-6 h-6 text-white" />
          <div className="text-white">알림</div>

          {/* <Cctv className="w-6 h-6 text-white"/> */}
        </button>
      </Link>
      <Link to="/cctv" className="cursor-pointer">
        <button className="flex flex-col  items-center justify-center p-4 rounded-lg transition-colors active:bg-white/10">
          {/* <Settings className="w-6 h-6 text-white" /> */}
          <Cctv className="w-6 h-6 text-white" />
          <div className="text-white">카메라</div>
        </button>
      </Link>
    </div>
  );
}

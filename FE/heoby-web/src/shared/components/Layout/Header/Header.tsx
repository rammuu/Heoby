// import { Menu } from "lucide-react";
import LogoIcon from "@/assets/icons/logo.svg";
import { APP_ROUTES, PAGE_TITLES } from "@/shared/constants/routes";
import { Link, useLocation } from "react-router-dom";
import { Container } from "../Container/Container";

export function Header() {
  const location = useLocation();
  const pageTitle = PAGE_TITLES[location.pathname as keyof typeof PAGE_TITLES];

  return (
    <header className="w-full shadow-sm">
      <Container>
        <div className="flex justify-between items-center h-16">
          <Link to={APP_ROUTES.home}>
            <div className="flex items-center gap-2">
              {pageTitle ? (
                <span className="text-2xl font-bold">{pageTitle}</span>
              ) : (
                <img src={LogoIcon} alt="Heoby" className="h-24 w-24" />
              )}
            </div>
          </Link>

          <div className="flex items-center">
            <div className="hidden lg:block">
              <Link
                to={APP_ROUTES.map}
                className="px-4 py-2 hover:bg-gray-100 rounded"
              >
                지도
              </Link>
              <Link
                to={APP_ROUTES.notifications}
                className="px-4 py-2 hover:bg-gray-100 rounded"
              >
                알림
              </Link>
              <Link
                to={APP_ROUTES.cctv}
                className="px-4 py-2 hover:bg-gray-100 rounded"
              >
                카메라
              </Link>
            </div>
            <Link
              to={APP_ROUTES.profile}
              className="px-4 py-2 hover:bg-gray-100 rounded"
            >
              Login
            </Link>
          </div>
        </div>
      </Container>
    </header>
  );
}

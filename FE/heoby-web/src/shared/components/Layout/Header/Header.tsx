// import { Menu } from "lucide-react";
import { Link } from "react-router-dom";
import LogoIcon from "../../../../assets/icons/logo.svg";
import { APP_ROUTES } from "../../../../routes/routes";
import { Container } from "../Container/Container";
export function Header() {
  return (
    <header className="w-full shadow-sm">
      <Container>
        <div className="flex justify-between items-center h-16">
          <div className="flex items-center gap-2">
            <img src={LogoIcon} alt="Heoby" className="h-24 w-24" />
          </div>
          <Link
            to={APP_ROUTES.profile}
            className="px-4 py-2 hover:bg-gray-100 rounded"
          >
            Login
          </Link>
        </div>
      </Container>
    </header>
  );
}

import { BottomNavBar } from "./BottomNavBar/BottomNavBar";
import { Container } from "./Container/Container";
import { Header } from "./Header/Header";

export interface BaseLayoutProps {
  title?: string;
  children: React.ReactNode;
}

export function BaseLayout({ children }: BaseLayoutProps) {
  return (
    <div className="flex flex-col bg-gradient-primary min-h-screen">
      <Header />
      <main className="flex-1 mb-[72px] lg:mb-6">
        <Container>{children}</Container>
      </main>
      <BottomNavBar />
    </div>
  );
}

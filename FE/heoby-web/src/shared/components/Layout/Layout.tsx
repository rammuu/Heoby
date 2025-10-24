import { SideBar } from "./SideBar/SideBar";

export interface LayoutProps {
  title: string;
  children: React.ReactNode;
}

export function Layout({ title, children }: LayoutProps) {
  return (
    <div className="flex">
      <SideBar />

      <main className="flex-1 bg-gradient-primary">
        <header className="m-8 text-2xl font-bold text-black">{title}</header>
        {children}
      </main>
    </div>
  );
}

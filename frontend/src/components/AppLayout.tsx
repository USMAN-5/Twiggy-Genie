
import type { ReactNode } from "react";
import Sidebar from "./Sidebar";

interface AppLayoutProps {
  title: string;
  subtitle?: string;
  children: ReactNode;
}

export default function AppLayout({
  title,
  subtitle,
  children,
}: AppLayoutProps) {
  return (
    <div className="app-layout">
      <Sidebar />

      <main className="workspace-main">
        <header className="workspace-header">
          <h1>{title}</h1>
          {subtitle && <p>{subtitle}</p>}
        </header>

        <div className="workspace-content">
          {children}
        </div>
      </main>
    </div>
  );
}

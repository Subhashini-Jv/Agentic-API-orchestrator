import { NavLink, Navigate, Route, Routes } from 'react-router-dom';

import { DashboardPage } from './pages/Dashboard';
import { ChatPage } from './pages/Chat';
import { HistoryPage } from './pages/History';
import { HomePage } from './pages/Home';
import { RegistryPage } from './pages/Registry';

function navClass({ isActive }: { isActive: boolean }) {
  return isActive
    ? 'rounded-full border border-citrus/40 bg-citrus/20 px-4 py-2 text-xs uppercase tracking-[0.24em] text-citrus'
    : 'rounded-full border border-white/10 bg-white/5 px-4 py-2 text-xs uppercase tracking-[0.24em] text-mist/80 transition hover:border-white/20 hover:text-white';
}

function App() {
  return (
    <div className="min-h-screen text-white">
      <header className="sticky top-0 z-20 border-b border-white/10 bg-night/70 backdrop-blur-xl">
        <div className="mx-auto flex w-full max-w-[1600px] flex-col gap-4 px-4 py-4 md:flex-row md:items-center md:justify-between md:px-8 xl:px-12">
          <div>
            <div className="text-sm uppercase tracking-[0.32em] text-citrus">Intelligent API Orchestrator</div>
          </div>

          <nav className="flex flex-wrap items-center gap-2">
            <NavLink to="/" className={navClass} end>
              Home
            </NavLink>
            <NavLink to="/chat" className={navClass}>
              Chat
            </NavLink>
            <NavLink to="/dashboard" className={navClass}>
              Dashboard
            </NavLink>
            <NavLink to="/registry" className={navClass}>
              Registry
            </NavLink>
            <NavLink to="/history" className={navClass}>
              History
            </NavLink>
          </nav>
        </div>
      </header>

      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/chat" element={<ChatPage />} />
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/registry" element={<RegistryPage />} />
        <Route path="/history" element={<HistoryPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </div>
  );
}

export default App;

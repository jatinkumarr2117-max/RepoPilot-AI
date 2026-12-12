import { lazy, Suspense, useState } from 'react';

import {
  BrowserRouter,
  Routes,
  Route,
  NavLink,
} from 'react-router-dom';

import {
  LayoutDashboard,
  FolderGit2,
  Bot,
  Bug,
  GitPullRequest,
  FlaskConical,
  History,
  Settings,
  X,
  GitBranch,
  Menu,
} from 'lucide-react';

import Sidebar from './components/layout/Sidebar';
import Topbar from './components/layout/Topbar';

import { AuthProvider } from './context/AuthContext';
import ProtectedRoute from './components/common/ProtectedRoute';

// Lazy-loaded application pages
const Dashboard = lazy(() => import('./pages/Dashboard'));
const Repositories = lazy(() => import('./pages/Repositories'));
const Investigation = lazy(() => import('./pages/Investigation'));
const Bugs = lazy(() => import('./pages/Bugs'));
const Changes = lazy(() => import('./pages/Changes'));
const Tests = lazy(() => import('./pages/Tests'));
const HistoryPage = lazy(() => import('./pages/History'));
const SettingsPage = lazy(() => import('./pages/Settings'));

// Lazy-loaded authentication pages
const Login = lazy(() => import('./pages/Login'));
const Register = lazy(() => import('./pages/Register'));
const ForgotPassword = lazy(() => import('./pages/ForgotPassword'));
const ResetPassword = lazy(() => import('./pages/ResetPassword'));
const VerifyEmail = lazy(() => import('./pages/VerifyEmail'));

const mobileNavigation = [
  { name: 'Dashboard', path: '/', icon: LayoutDashboard },
  { name: 'Repositories', path: '/repositories', icon: FolderGit2 },
  { name: 'AI Investigation', path: '/investigation', icon: Bot },
  { name: 'Bug Reports', path: '/bugs', icon: Bug },
  { name: 'Code Changes', path: '/changes', icon: GitPullRequest },
  { name: 'Test Results', path: '/tests', icon: FlaskConical },
  { name: 'History', path: '/history', icon: History },
  { name: 'Settings', path: '/settings', icon: Settings },
];

function LoadingScreen() {
  return (
    <div className="flex min-h-[60vh] items-center justify-center bg-[#160A0F]">
      <div className="flex flex-col items-center gap-4">
        <div className="h-10 w-10 animate-spin rounded-full border-2 border-[#8B263D]/30 border-t-[#B14A62]" />

        <p className="text-sm text-[#B98A91]">
          Loading RepoPilot AI...
        </p>
      </div>
    </div>
  );
}

function PlaceholderPage({ title }: { title: string }) {
  return (
    <div className="rounded-xl border border-white/10 bg-[#351923] p-5 sm:p-8">
      <h1 className="text-xl font-bold text-[#F4EBDD] sm:text-2xl">
        {title}
      </h1>

      <p className="mt-3 text-sm text-[#B98A91]">
        This section is under development.
      </p>
    </div>
  );
}

function AppLayout() {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  return (
    <div className="flex h-dvh overflow-hidden bg-[#160A0F]">

      {/* Desktop Sidebar */}
      <div className="hidden md:block">
        <Sidebar />
      </div>

      <div className="flex min-w-0 flex-1 flex-col">

        {/* Topbar */}
        <div className="flex min-w-0 items-center border-b border-white/[0.06]">

          <button
            type="button"
            aria-label="Open navigation menu"
            aria-expanded={mobileMenuOpen}
            onClick={() => setMobileMenuOpen(true)}
            className="ml-3 rounded-lg p-2 text-[#F4EBDD] transition hover:bg-white/[0.06] md:hidden"
          >
            <Menu size={21} />
          </button>

          <div className="min-w-0 flex-1">
            <Topbar />
          </div>

        </div>

        {/* Main Content */}
        <main className="app-background min-w-0 flex-1 overflow-x-hidden overflow-y-auto p-4 sm:p-6 md:p-8">

          <Suspense fallback={<LoadingScreen />}>
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/repositories" element={<Repositories />} />
              <Route path="/investigation" element={<Investigation />} />
              <Route path="/bugs" element={<Bugs />} />
              <Route path="/changes" element={<Changes />} />
              <Route path="/tests" element={<Tests />} />
              <Route path="/history" element={<HistoryPage />} />
              <Route path="/settings" element={<SettingsPage />} />

              <Route
                path="*"
                element={<PlaceholderPage title="Page Not Found" />}
              />
            </Routes>
          </Suspense>

        </main>
      </div>

      {/* Mobile Navigation */}
      {mobileMenuOpen && (
        <div className="fixed inset-0 z-50 md:hidden">

          <button
            type="button"
            aria-label="Close navigation"
            onClick={() => setMobileMenuOpen(false)}
            className="absolute inset-0 bg-black/70 backdrop-blur-sm"
          />

          <aside className="absolute bottom-0 left-0 top-0 flex w-[280px] max-w-[85vw] flex-col border-r border-[#B14A62]/20 bg-[#160A0F] shadow-2xl">

            {/* Mobile Header */}
            <div className="flex h-[76px] shrink-0 items-center justify-between border-b border-white/[0.08] px-5">

              <div className="flex items-center gap-3">

                <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#8B263D] text-[#F4EBDD]">
                  <GitBranch size={21} />
                </div>

                <div>
                  <h2 className="font-bold text-[#F4EBDD]">
                    RepoPilot
                  </h2>

                  <p className="text-[10px] uppercase tracking-wider text-[#B98A91]">
                    AI Engineering
                  </p>
                </div>

              </div>

              <button
                type="button"
                aria-label="Close menu"
                onClick={() => setMobileMenuOpen(false)}
                className="rounded-lg p-2 text-[#B98A91] transition hover:bg-white/[0.06]"
              >
                <X size={20} />
              </button>

            </div>

            {/* Navigation Links */}
            <nav className="flex-1 space-y-1 overflow-y-auto p-3">

              {mobileNavigation.map((item) => {
                const Icon = item.icon;

                return (
                  <NavLink
                    key={item.path}
                    to={item.path}
                    end={item.path === '/'}
                    onClick={() => setMobileMenuOpen(false)}
                    className={({ isActive }) =>
                      `flex items-center gap-3 rounded-xl border px-3 py-3 text-sm transition ${
                        isActive
                          ? 'border-[#B14A62]/20 bg-[#8B263D]/20 font-semibold text-[#D8B7A0]'
                          : 'border-transparent text-[#B98A91] hover:bg-white/[0.04]'
                      }`
                    }
                  >
                    <Icon size={18} />
                    <span>{item.name}</span>
                  </NavLink>
                );
              })}

            </nav>

            {/* Footer */}
            <div className="border-t border-white/[0.08] p-4">
              <p className="text-center text-[10px] text-[#B98A91]/50">
                REPOPILOT AI
              </p>
            </div>

          </aside>
        </div>
      )}

    </div>
  );
}

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Suspense fallback={<LoadingScreen />}>

          <Routes>

            {/* Public Authentication Routes */}
            <Route path="/login" element={<Login />} />
            <Route path="/register" element={<Register />} />
            <Route path="/forgot-password" element={<ForgotPassword />} />
            <Route path="/reset-password" element={<ResetPassword />} />
            <Route path="/verify-email" element={<VerifyEmail />} />

            {/* Protected Application Routes */}
            <Route element={<ProtectedRoute />}>
              <Route path="/*" element={<AppLayout />} />
            </Route>

          </Routes>

        </Suspense>
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;
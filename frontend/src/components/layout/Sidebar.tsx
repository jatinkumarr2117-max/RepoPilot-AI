import { NavLink } from 'react-router-dom';

import {
  LayoutDashboard,
  FolderGit2,
  Bot,
  Bug,
  GitPullRequest,
  FlaskConical,
  History,
  Settings,
  GitBranch,
  ChevronDown,
  Sparkles,
  ShieldCheck,
} from 'lucide-react';

import type { LucideIcon } from 'lucide-react';

interface NavigationItem {
  name: string;
  path: string;
  icon: LucideIcon;
}

const navigationItems: NavigationItem[] = [
  { name: 'Dashboard', path: '/', icon: LayoutDashboard },
  { name: 'Repositories', path: '/repositories', icon: FolderGit2 },
  { name: 'AI Investigation', path: '/investigation', icon: Bot },
  { name: 'Bug Reports', path: '/bugs', icon: Bug },
  { name: 'Code Changes', path: '/changes', icon: GitPullRequest },
  { name: 'Test Results', path: '/tests', icon: FlaskConical },
  { name: 'History', path: '/history', icon: History },
];

function Sidebar() {
  return (
    <aside className="relative hidden h-screen w-64 shrink-0 flex-col overflow-hidden border-r border-[#B14A62]/15 bg-[#160A0F] text-[#F4EBDD] md:flex">

      {/* BACKGROUND GLOW */}
      <div className="pointer-events-none absolute -left-24 top-20 h-64 w-64 rounded-full bg-[#8B263D]/10 blur-[90px]" />

      {/* LOGO */}
      <div className="relative flex h-[82px] shrink-0 items-center gap-3 border-b border-white/[0.07] px-5">

        <div className="relative flex h-11 w-11 items-center justify-center rounded-xl border border-[#D8B7A0]/20 bg-gradient-to-br from-[#8B263D] to-[#351923] shadow-[0_0_25px_rgba(139,38,61,0.25)]">
          <GitBranch size={23} strokeWidth={1.8} />

          <span className="absolute -bottom-1 -right-1 h-3 w-3 rounded-full border-2 border-[#160A0F] bg-[#D8B7A0]" />
        </div>

        <div>
          <h1 className="text-[19px] font-bold tracking-tight text-[#F4EBDD]">
            RepoPilot
          </h1>

          <p className="mt-0.5 text-[10px] font-medium uppercase tracking-[0.16em] text-[#B98A91]">
            AI Engineering
          </p>
        </div>
      </div>

      {/* WORKSPACE SELECTOR */}
      <div className="relative shrink-0 px-3 pb-5 pt-6">

        <p className="mb-2 px-2 text-[10px] font-semibold uppercase tracking-[0.18em] text-[#B98A91]/70">
          Current workspace
        </p>

        <button
          type="button"
          className="group flex w-full items-center justify-between rounded-xl border border-[#B14A62]/15 bg-[#351923]/65 px-3 py-3 text-left transition-all duration-300 hover:border-[#B14A62]/40 hover:bg-[#351923]"
        >
          <div className="flex items-center gap-3">

            <div className="flex h-9 w-9 items-center justify-center rounded-lg border border-[#B14A62]/20 bg-[#8B263D]/15 text-[#D8B7A0]">
              <GitBranch size={17} />
            </div>

            <div>
              <p className="text-[13px] font-semibold text-[#F4EBDD]">
                Workspace
              </p>

              <p className="mt-0.5 text-[10px] text-[#B98A91]">
                Developer workspace
              </p>
            </div>

          </div>

          <ChevronDown
            size={15}
            className="text-[#B98A91] transition-transform duration-300 group-hover:translate-y-0.5"
          />
        </button>
      </div>

      {/* NAVIGATION */}
      <nav className="relative min-h-0 flex-1 space-y-1 overflow-y-auto px-3 pb-4">

        <div className="mb-3 flex items-center justify-between px-3">
          <span className="text-[10px] font-semibold uppercase tracking-[0.18em] text-[#B98A91]/70">
            Main menu
          </span>

          <span className="text-[9px] text-[#B98A91]/40">
            01 — 07
          </span>
        </div>

        {navigationItems.map((item, index) => {
          const Icon = item.icon;

          return (
            <NavLink
              key={item.path}
              to={item.path}
              end={item.path === '/'}
              className={({ isActive }) =>
                `group relative flex items-center gap-3 overflow-hidden rounded-xl px-3 py-[11px] text-[12px] transition-all duration-300 ${
                  isActive
                    ? 'border border-[#B14A62]/20 bg-gradient-to-r from-[#8B263D]/25 to-[#351923]/30 font-semibold text-[#F4EBDD] shadow-[inset_0_0_20px_rgba(139,38,61,0.08)]'
                    : 'border border-transparent text-[#B98A91] hover:border-white/[0.05] hover:bg-white/[0.035] hover:text-[#F4EBDD]'
                }`
              }
            >
              {({ isActive }) => (
                <>
                  {isActive && (
                    <span className="absolute bottom-2 left-0 top-2 w-[3px] rounded-r-full bg-[#D8B7A0] shadow-[0_0_12px_rgba(216,183,160,0.7)]" />
                  )}

                  <Icon
                    size={17}
                    strokeWidth={1.8}
                    className={`transition-all duration-300 ${
                      isActive
                        ? 'text-[#D8B7A0]'
                        : 'text-[#B98A91]/75 group-hover:translate-x-0.5 group-hover:text-[#D8B7A0]'
                    }`}
                  />

                  <span>{item.name}</span>

                  {isActive && (
                    <span className="ml-auto h-1.5 w-1.5 rounded-full bg-[#D8B7A0] shadow-[0_0_9px_rgba(216,183,160,0.8)]" />
                  )}

                  {!isActive && (
                    <span className="ml-auto text-[9px] text-[#B98A91]/30">
                      {String(index + 1).padStart(2, '0')}
                    </span>
                  )}
                </>
              )}
            </NavLink>
          );
        })}
      </nav>

      {/* BOTTOM SECTION */}
      <div className="relative shrink-0 border-t border-white/[0.07] p-3">

        {/* AI STATUS CARD */}
        <div className="mb-3 overflow-hidden rounded-xl border border-[#B14A62]/20 bg-gradient-to-br from-[#5B1728]/35 via-[#351923]/50 to-[#260D17]/70 p-3">

          <div className="mb-2 flex items-center justify-between">

            <div className="flex items-center gap-2">
              <Sparkles size={16} className="text-[#D8B7A0]" />

              <span className="text-[11px] font-semibold text-[#F4EBDD]">
                AI Engineering
              </span>
            </div>

            <span className="flex items-center gap-1.5 rounded-full border border-[#D8B7A0]/15 bg-[#D8B7A0]/[0.06] px-2 py-1 text-[9px] text-[#D8B7A0]">
              <span className="h-1.5 w-1.5 rounded-full bg-[#D8B7A0]" />
              Ready
            </span>

          </div>

          <p className="text-[10px] leading-relaxed text-[#B98A91]">
            Investigate issues, review proposed fixes and validate code.
          </p>

          <div className="mt-3 h-px bg-gradient-to-r from-[#B14A62]/40 to-transparent" />

          <div className="mt-2 flex items-center gap-2">
            <ShieldCheck size={12} className="text-[#D8B7A0]/70" />

            <span className="text-[9px] text-[#B98A91]/70">
              Human approval required
            </span>
          </div>
        </div>

        {/* SETTINGS */}
        <NavLink
          to="/settings"
          className={({ isActive }) =>
            `group flex items-center gap-3 rounded-xl border px-3 py-3 text-[12px] transition-all duration-300 ${
              isActive
                ? 'border-[#B14A62]/20 bg-[#8B263D]/15 text-[#D8B7A0]'
                : 'border-transparent text-[#B98A91] hover:border-white/[0.05] hover:bg-white/[0.035] hover:text-[#F4EBDD]'
            }`
          }
        >
          <Settings
            size={17}
            className="transition-transform duration-500 group-hover:rotate-45"
          />

          <span>Settings</span>
        </NavLink>

        <p className="mt-4 text-center text-[9px] tracking-wider text-[#B98A91]/35">
          REPOPILOT AI · WORKSPACE
        </p>

      </div>
    </aside>
  );
}

export default Sidebar;
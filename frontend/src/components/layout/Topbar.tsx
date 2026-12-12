import { useState } from 'react';
import { useNavigate } from 'react-router-dom';

import {
  Search,
  Bell,
  User,
  Settings,
  LogOut,
  ChevronDown,
  X,
} from 'lucide-react';

export default function Topbar() {
  const [searchOpen, setSearchOpen] = useState(false);
  const [profileOpen, setProfileOpen] = useState(false);
  const [notificationsOpen, setNotificationsOpen] = useState(false);

  const navigate = useNavigate();

  const openSettings = () => {
    setProfileOpen(false);
    navigate('/settings');
  };

  const logout = () => {
    setProfileOpen(false);
    navigate('/login');
  };

  return (
    <header className="relative z-30 flex h-[76px] w-full items-center justify-between gap-3 border-b border-white/[0.06] bg-[#160A0F]/90 px-4 backdrop-blur-xl sm:px-6">

      {/* Brand */}
      <div className="min-w-0">
        <p className="hidden text-[10px] font-semibold uppercase tracking-[0.22em] text-[#B98A91] sm:block">
          REPOPILOT AI
        </p>

        <h2 className="text-sm font-semibold text-[#F4EBDD]">
          Engineering Workspace
        </h2>
      </div>

      {/* Actions */}
      <div className="flex shrink-0 items-center gap-2 sm:gap-3">

        {/* Search */}
        <div className="relative">
          {searchOpen && (
            <div className="absolute right-0 top-12 z-50 w-56 sm:w-72">
              <input
                type="search"
                autoFocus
                placeholder="Search workspace..."
                aria-label="Search workspace"
                onKeyDown={(event) => {
                  if (event.key === 'Escape') {
                    setSearchOpen(false);
                  }
                }}
                className="w-full rounded-xl border border-[#8B263D]/40 bg-[#260D17] px-4 py-3 text-sm text-[#F4EBDD] outline-none placeholder:text-[#B98A91] focus:border-[#B14A62]"
              />
            </div>
          )}

          <button
            type="button"
            aria-label="Toggle search"
            aria-expanded={searchOpen}
            onClick={() => {
              setSearchOpen(!searchOpen);
              setNotificationsOpen(false);
              setProfileOpen(false);
            }}
            className="rounded-xl border border-white/[0.07] p-2.5 text-[#B98A91] transition hover:bg-[#351923] hover:text-[#F4EBDD]"
          >
            {searchOpen ? <X size={18} /> : <Search size={18} />}
          </button>
        </div>

        {/* Notifications */}
        <div className="relative">
          <button
            type="button"
            aria-label="Toggle notifications"
            aria-expanded={notificationsOpen}
            onClick={() => {
              setNotificationsOpen(!notificationsOpen);
              setProfileOpen(false);
              setSearchOpen(false);
            }}
            className="rounded-xl border border-white/[0.07] p-2.5 text-[#B98A91] transition hover:bg-[#351923] hover:text-[#F4EBDD]"
          >
            <Bell size={18} />
          </button>

          {notificationsOpen && (
            <div className="absolute right-0 top-12 z-50 w-72 rounded-xl border border-[#B14A62]/20 bg-[#260D17] p-5 shadow-2xl">
              <h3 className="text-sm font-semibold text-[#F4EBDD]">
                Notifications
              </h3>

              <div className="py-6 text-center">
                <Bell
                  size={25}
                  className="mx-auto text-[#8B263D]"
                />

                <p className="mt-3 text-sm text-[#F4EBDD]">
                  No notifications
                </p>

                <p className="mt-1 text-xs text-[#B98A91]">
                  You're all caught up.
                </p>
              </div>
            </div>
          )}
        </div>

        {/* Profile */}
        <div className="relative">
          <button
            type="button"
            aria-label="Toggle profile menu"
            aria-expanded={profileOpen}
            onClick={() => {
              setProfileOpen(!profileOpen);
              setNotificationsOpen(false);
              setSearchOpen(false);
            }}
            className="flex items-center gap-2 rounded-xl border border-white/[0.07] bg-[#260D17] p-1.5 transition hover:border-[#B14A62]/40"
          >
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-[#8B263D] text-[#F4EBDD]">
              <User size={17} />
            </div>

            <div className="hidden text-left sm:block">
              <p className="text-xs font-semibold text-[#F4EBDD]">
                User
              </p>

              <p className="text-[10px] text-[#B98A91]">
                Workspace Member
              </p>
            </div>

            <ChevronDown
              size={15}
              className="hidden text-[#B98A91] sm:block"
            />
          </button>

          {profileOpen && (
            <div className="absolute right-0 top-12 z-50 w-52 overflow-hidden rounded-xl border border-[#B14A62]/20 bg-[#260D17] shadow-2xl">

              <div className="border-b border-white/[0.07] p-4">
                <p className="text-sm font-semibold text-[#F4EBDD]">
                  My Account
                </p>

                <p className="mt-1 text-xs text-[#B98A91]">
                  Workspace settings
                </p>
              </div>

              <button
                type="button"
                onClick={openSettings}
                className="flex w-full items-center gap-3 px-4 py-3 text-sm text-[#B98A91] transition hover:bg-white/[0.05] hover:text-[#F4EBDD]"
              >
                <Settings size={16} />
                Settings
              </button>

              <button
                type="button"
                onClick={logout}
                className="flex w-full items-center gap-3 border-t border-white/[0.07] px-4 py-3 text-sm text-[#B98A91] transition hover:bg-[#8B263D]/15 hover:text-[#F4EBDD]"
              >
                <LogOut size={16} />
                Sign out
              </button>

            </div>
          )}
        </div>

      </div>
    </header>
  );
}
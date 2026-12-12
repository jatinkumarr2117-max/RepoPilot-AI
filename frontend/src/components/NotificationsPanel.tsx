import { useEffect, useRef, useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import {
  Bell,
  Check,
  CheckCheck,
  Trash2,
  X,
  GitPullRequest,
  Bug,
  FlaskConical,
  Sparkles,
  Info,
} from 'lucide-react';

type NotificationType = 'investigation' | 'bug' | 'test' | 'change' | 'system';

interface Notification {
  id: number;
  title: string;
  message: string;
  time: string;
  type: NotificationType;
  read: boolean;
}

const initialNotifications: Notification[] = [
  {
    id: 1,
    title: 'Welcome to RepoPilot AI',
    message: 'Your engineering workspace is ready to configure.',
    time: 'Just now',
    type: 'system',
    read: false,
  },
  {
    id: 2,
    title: 'Investigation workspace',
    message: 'Connect a repository to begin your first investigation.',
    time: 'A moment ago',
    type: 'investigation',
    read: false,
  },
  {
    id: 3,
    title: 'Testing module',
    message: 'Your test results will appear here once execution is connected.',
    time: 'Recently',
    type: 'test',
    read: true,
  },
];

const iconMap = {
  investigation: Sparkles,
  bug: Bug,
  test: FlaskConical,
  change: GitPullRequest,
  system: Info,
};

export default function NotificationsPanel() {
  const [isOpen, setIsOpen] = useState(false);
  const [notifications, setNotifications] =
    useState<Notification[]>(initialNotifications);

  const panelRef = useRef<HTMLDivElement>(null);

  const unreadCount = notifications.filter(
    (notification) => !notification.read,
  ).length;

  useEffect(() => {
    const handleOutsideClick = (event: MouseEvent) => {
      if (
        panelRef.current &&
        !panelRef.current.contains(event.target as Node)
      ) {
        setIsOpen(false);
      }
    };

    const handleEscape = (event: KeyboardEvent) => {
      if (event.key === 'Escape') setIsOpen(false);
    };

    document.addEventListener('mousedown', handleOutsideClick);
    document.addEventListener('keydown', handleEscape);

    return () => {
      document.removeEventListener('mousedown', handleOutsideClick);
      document.removeEventListener('keydown', handleEscape);
    };
  }, []);

  const markAsRead = (id: number) => {
    setNotifications((previous) =>
      previous.map((notification) =>
        notification.id === id
          ? { ...notification, read: true }
          : notification,
      ),
    );
  };

  const markAllAsRead = () => {
    setNotifications((previous) =>
      previous.map((notification) => ({
        ...notification,
        read: true,
      })),
    );
  };

  const clearAll = () => {
    setNotifications([]);
  };

  return (
    <div className="relative" ref={panelRef}>
      <motion.button
        type="button"
        aria-label={`Notifications, ${unreadCount} unread`}
        aria-expanded={isOpen}
        onClick={() => setIsOpen((previous) => !previous)}
        whileTap={{ scale: 0.92 }}
        className="group relative rounded-xl border border-transparent p-2 text-[#B98A91] transition-all hover:border-[#B14A62]/20 hover:bg-[#8B263D]/10 hover:text-[#D8B7A0] sm:p-2.5"
      >
        <Bell size={18} />

        {unreadCount > 0 && (
          <>
            <span className="absolute right-2 top-2 h-1.5 w-1.5 rounded-full bg-[#B14A62] shadow-[0_0_8px_rgba(177,74,98,0.8)]" />

            <span className="absolute -right-1 -top-1 flex h-4 min-w-4 items-center justify-center rounded-full border border-[#160A0F] bg-[#8B263D] px-1 text-[9px] font-bold text-[#F4EBDD]">
              {unreadCount}
            </span>
          </>
        )}
      </motion.button>

      <AnimatePresence>
        {isOpen && (
          <motion.div
            initial={{ opacity: 0, y: 8, scale: 0.97 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 8, scale: 0.97 }}
            transition={{ duration: 0.18 }}
            className="absolute right-0 top-full z-50 mt-3 w-[min(360px,calc(100vw-24px))] overflow-hidden rounded-2xl border border-[#B14A62]/25 bg-[#260D17] shadow-2xl shadow-black/50"
          >
            {/* HEADER */}
            <div className="flex items-center justify-between border-b border-[#B14A62]/15 bg-[#351923]/60 p-4">
              <div>
                <h3 className="text-sm font-semibold text-[#F4EBDD]">
                  Notifications
                </h3>
                <p className="mt-1 text-[10px] text-[#B98A91]">
                  {unreadCount} unread notifications
                </p>
              </div>

              <button
                type="button"
                onClick={() => setIsOpen(false)}
                aria-label="Close notifications"
                className="rounded-lg p-1.5 text-[#B98A91] transition hover:bg-[#8B263D]/20 hover:text-[#F4EBDD]"
              >
                <X size={16} />
              </button>
            </div>

            {/* ACTIONS */}
            {notifications.length > 0 && (
              <div className="flex items-center justify-between border-b border-[#B14A62]/10 px-4 py-2.5">
                <button
                  type="button"
                  onClick={markAllAsRead}
                  disabled={unreadCount === 0}
                  className="flex items-center gap-1.5 text-[10px] text-[#D8B7A0] transition hover:text-[#F4EBDD] disabled:opacity-40"
                >
                  <CheckCheck size={13} />
                  Mark all as read
                </button>

                <button
                  type="button"
                  onClick={clearAll}
                  className="flex items-center gap-1.5 text-[10px] text-[#B98A91] transition hover:text-[#F0A0AA]"
                >
                  <Trash2 size={13} />
                  Clear all
                </button>
              </div>
            )}

            {/* NOTIFICATION LIST */}
            <div className="max-h-[350px] overflow-y-auto">
              {notifications.length === 0 ? (
                <div className="flex flex-col items-center px-5 py-12 text-center">
                  <div className="mb-3 flex h-12 w-12 items-center justify-center rounded-2xl border border-[#B14A62]/20 bg-[#351923] text-[#D8B7A0]">
                    <Bell size={21} />
                  </div>

                  <p className="text-sm font-medium text-[#F4EBDD]">
                    All caught up
                  </p>

                  <p className="mt-1 text-xs text-[#B98A91]">
                    You have no notifications right now.
                  </p>
                </div>
              ) : (
                notifications.map((notification) => {
                  const Icon = iconMap[notification.type];

                  return (
                    <div
                      key={notification.id}
                      className={`flex gap-3 border-b border-[#B14A62]/10 px-4 py-4 transition hover:bg-[#351923]/50 ${
                        !notification.read ? 'bg-[#8B263D]/[0.07]' : ''
                      }`}
                    >
                      <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-[#B14A62]/20 bg-[#351923] text-[#D8B7A0]">
                        <Icon size={16} />
                      </div>

                      <div className="min-w-0 flex-1">
                        <div className="flex items-start justify-between gap-2">
                          <p className="text-xs font-semibold text-[#F4EBDD]">
                            {notification.title}
                          </p>

                          {!notification.read && (
                            <span className="mt-1 h-1.5 w-1.5 shrink-0 rounded-full bg-[#B14A62]" />
                          )}
                        </div>

                        <p className="mt-1 text-[11px] leading-relaxed text-[#B98A91]">
                          {notification.message}
                        </p>

                        <div className="mt-2 flex items-center justify-between">
                          <span className="text-[9px] text-[#B98A91]/60">
                            {notification.time}
                          </span>

                          {!notification.read && (
                            <button
                              type="button"
                              onClick={() => markAsRead(notification.id)}
                              className="flex items-center gap-1 text-[10px] text-[#D8B7A0] hover:text-[#F4EBDD]"
                            >
                              <Check size={12} />
                              Mark read
                            </button>
                          )}
                        </div>
                      </div>
                    </div>
                  );
                })
              )}
            </div>

            {/* FOOTER */}
            <div className="border-t border-[#B14A62]/15 bg-[#351923]/40 px-4 py-3 text-center">
              <p className="text-[9px] tracking-wide text-[#B98A91]/70">
                REPOPILOT AI · WORKSPACE NOTIFICATIONS
              </p>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
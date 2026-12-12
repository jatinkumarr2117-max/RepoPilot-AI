import { useMemo, useState } from 'react';

import {
  History,
  Search,
  Filter,
  Activity,
  GitBranch,
  Bug,
  GitPullRequest,
  FlaskConical,
  Clock3,
  CalendarDays,
  ChevronRight,
  FileCode2,
} from 'lucide-react';

type HistoryType =
  | 'Investigation'
  | 'Bug Detection'
  | 'Code Changes'
  | 'Testing';

interface HistoryItem {
  id: string;
  title: string;
  description: string;
  type: HistoryType;
  repository: string;
  date: string;
  status: string;
}

const historyItems: HistoryItem[] = [];

const activityTypes = [
  'All Activities',
  'Investigation',
  'Bug Detection',
  'Code Changes',
  'Testing',
];

function HistoryPage() {
  const [search, setSearch] = useState('');
  const [selectedType, setSelectedType] = useState('All Activities');

  const filteredHistory = useMemo(() => {
    const query = search.trim().toLowerCase();

    return historyItems.filter((item) => {
      const matchesSearch =
        item.title.toLowerCase().includes(query) ||
        item.description.toLowerCase().includes(query) ||
        item.repository.toLowerCase().includes(query) ||
        item.type.toLowerCase().includes(query);

      const matchesType =
        selectedType === 'All Activities' ||
        item.type === selectedType;

      return matchesSearch && matchesType;
    });
  }, [search, selectedType]);

  const activityCards = [
    { title: 'Investigations', icon: Activity },
    { title: 'Bug Detections', icon: Bug },
    { title: 'Code Changes', icon: GitPullRequest },
    { title: 'Test Executions', icon: FlaskConical },
  ];

  const getActivityIcon = (type: HistoryType) => {
    switch (type) {
      case 'Investigation':
        return Activity;
      case 'Bug Detection':
        return Bug;
      case 'Code Changes':
        return GitPullRequest;
      case 'Testing':
        return FlaskConical;
      default:
        return Activity;
    }
  };

  const clearFilters = () => {
    setSearch('');
    setSelectedType('All Activities');
  };

  const hasActiveFilters =
    search.trim() !== '' || selectedType !== 'All Activities';

  return (
    <div className="mx-auto w-full max-w-[1600px] space-y-6 text-[#F4EBDD]">

      {/* PAGE HEADER */}
      <section className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <div className="mb-2 flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.2em] text-[#B14A62]">
            <History size={15} />
            Activity Records
          </div>

          <h1 className="text-2xl font-bold tracking-tight sm:text-3xl">
            History
          </h1>

          <p className="mt-2 max-w-xl text-sm leading-6 text-[#B98A91]">
            Track previous investigations, detected bugs, proposed patches,
            and test executions across your repositories.
          </p>
        </div>

        <div className="flex items-center gap-2 self-start rounded-xl border border-[#B14A62]/20 bg-[#351923]/60 px-4 py-3">
          <Clock3 size={17} className="text-[#D8B7A0]" />

          <span className="text-xs font-medium text-[#B98A91]">
            Activity Timeline
          </span>
        </div>
      </section>

      {/* SUMMARY CARDS */}
      <section className="grid grid-cols-2 gap-3 xl:grid-cols-4">
        {activityCards.map((card) => {
          const Icon = card.icon;

          return (
            <div
              key={card.title}
              className="glass-panel rounded-2xl p-4 transition-all duration-300 hover:border-[#B14A62]/40 sm:p-5"
            >
              <div className="flex items-center justify-between">
                <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-[#B14A62]/20 bg-[#8B263D]/15 text-[#D8B7A0]">
                  <Icon size={19} />
                </div>

                <span className="text-2xl font-bold text-[#F4EBDD]">
                  —
                </span>
              </div>

              <p className="mt-4 text-xs font-medium text-[#B98A91] sm:text-sm">
                {card.title}
              </p>
            </div>
          );
        })}
      </section>

      {/* FILTER AND SEARCH */}
      <section className="glass-panel rounded-2xl p-4 sm:p-5">
        <div className="mb-4 flex flex-col justify-between gap-2 sm:flex-row sm:items-center">
          <div>
            <h2 className="text-base font-semibold">
              Activity Timeline
            </h2>

            <p className="mt-1 text-xs text-[#B98A91]">
              Browse your previous RepoPilot AI operations.
            </p>
          </div>

          <span className="text-xs text-[#B98A91]">
            {filteredHistory.length} records
          </span>
        </div>

        <div className="flex flex-col gap-3 sm:flex-row">
          {/* SEARCH */}
          <div className="relative min-w-0 flex-1">
            <Search
              size={17}
              className="absolute left-3 top-1/2 -translate-y-1/2 text-[#B98A91]"
            />

            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search activities or repositories..."
              aria-label="Search activity history"
              className="h-11 w-full rounded-xl border border-[#B14A62]/20 bg-[#160A0F]/70 pl-10 pr-4 text-sm text-[#F4EBDD] outline-none transition-all placeholder:text-[#B98A91]/50 focus:border-[#B14A62]/60"
            />
          </div>

          {/* FILTER */}
          <div className="relative sm:w-52">
            <Filter
              size={16}
              className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-[#D8B7A0]"
            />

            <select
              value={selectedType}
              onChange={(e) => setSelectedType(e.target.value)}
              aria-label="Filter activity type"
              className="h-11 w-full appearance-none rounded-xl border border-[#B14A62]/20 bg-[#260D17] pl-10 pr-4 text-sm text-[#F4EBDD] outline-none focus:border-[#B14A62]/60"
            >
              {activityTypes.map((type) => (
                <option key={type} value={type}>
                  {type}
                </option>
              ))}
            </select>
          </div>
        </div>
      </section>

      {/* HISTORY CONTENT */}
      <section className="glass-panel min-h-[350px] overflow-hidden rounded-2xl">
        <div className="flex items-center justify-between border-b border-[#B14A62]/15 px-5 py-4">
          <div className="flex items-center gap-2">
            <CalendarDays size={17} className="text-[#D8B7A0]" />

            <h2 className="text-sm font-semibold">
              Recent Activity
            </h2>
          </div>

          <span className="text-[10px] uppercase tracking-wider text-[#B98A91]">
            Timeline
          </span>
        </div>

        {filteredHistory.length === 0 ? (
          <div className="flex min-h-[300px] flex-col items-center justify-center px-5 py-12 text-center">
            <div className="relative mb-5">
              <div className="absolute inset-0 rounded-full bg-[#8B263D]/20 blur-2xl" />

              <div className="relative flex h-20 w-20 items-center justify-center rounded-2xl border border-[#B14A62]/25 bg-[#351923] text-[#D8B7A0]">
                <History size={34} />
              </div>
            </div>

            <h3 className="text-lg font-semibold text-[#F4EBDD]">
              {hasActiveFilters
                ? 'No matching activities'
                : 'No activity recorded yet'}
            </h3>

            <p className="mt-2 max-w-sm text-sm leading-6 text-[#B98A91]">
              {hasActiveFilters
                ? 'Try changing your search or activity filter.'
                : 'Your repository investigations, bug reports, code changes, and test execution records will appear here once connected to the backend.'}
            </p>

            {hasActiveFilters && (
              <button
                type="button"
                onClick={clearFilters}
                className="mt-5 rounded-lg border border-[#B14A62]/30 bg-[#8B263D]/15 px-4 py-2 text-xs font-semibold text-[#D8B7A0] transition hover:bg-[#8B263D]/30"
              >
                Clear Filters
              </button>
            )}
          </div>
        ) : (
          <div className="divide-y divide-[#B14A62]/10">
            {filteredHistory.map((item) => {
              const Icon = getActivityIcon(item.type);

              return (
                <div
                  key={item.id}
                  className="flex flex-col gap-4 px-5 py-5 transition hover:bg-[#8B263D]/5 sm:flex-row sm:items-center"
                >
                  <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl border border-[#B14A62]/20 bg-[#8B263D]/15 text-[#D8B7A0]">
                    <Icon size={20} />
                  </div>

                  <div className="min-w-0 flex-1">
                    <h3 className="text-sm font-semibold">
                      {item.title}
                    </h3>

                    <p className="mt-1 text-xs text-[#B98A91]">
                      {item.description}
                    </p>

                    <div className="mt-3 flex flex-wrap items-center gap-3 text-[11px] text-[#B98A91]">
                      <span className="flex items-center gap-1">
                        <GitBranch size={13} />
                        {item.repository}
                      </span>

                      <span className="flex items-center gap-1">
                        <Clock3 size={13} />
                        {item.date}
                      </span>
                    </div>
                  </div>

                  <div className="flex items-center justify-between gap-3 sm:justify-end">
                    <span className="rounded-full border border-[#B14A62]/20 bg-[#8B263D]/10 px-3 py-1 text-[10px] text-[#D8B7A0]">
                      {item.status}
                    </span>

                    <ChevronRight
                      size={17}
                      className="text-[#B98A91]"
                    />
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </section>

      {/* ACTIVITY CATEGORIES */}
      <section className="grid grid-cols-1 gap-4 md:grid-cols-2">
        <div className="glass-panel rounded-2xl p-5">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#8B263D]/15 text-[#D8B7A0]">
              <FileCode2 size={19} />
            </div>

            <div>
              <h3 className="text-sm font-semibold">
                Repository Activity
              </h3>

              <p className="mt-1 text-xs text-[#B98A91]">
                Repository-related operations and changes.
              </p>
            </div>
          </div>

          <div className="mt-5 border-t border-[#B14A62]/15 pt-4">
            <p className="text-xs leading-6 text-[#B98A91]">
              Repository activity records will be populated through the
              repository management API.
            </p>
          </div>
        </div>

        <div className="glass-panel rounded-2xl p-5">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#8B263D]/15 text-[#D8B7A0]">
              <Activity size={19} />
            </div>

            <div>
              <h3 className="text-sm font-semibold">
                AI Agent Activity
              </h3>

              <p className="mt-1 text-xs text-[#B98A91]">
                AI investigation and analysis records.
              </p>
            </div>
          </div>

          <div className="mt-5 border-t border-[#B14A62]/15 pt-4">
            <p className="text-xs leading-6 text-[#B98A91]">
              Agent execution records will appear here after integration
              with the AI orchestration service.
            </p>
          </div>
        </div>
      </section>

      {/* FOOTER */}
      <div className="flex items-center justify-center gap-2 border-t border-[#B14A62]/10 py-5 text-[10px] tracking-wider text-[#B98A91]/50">
        <GitBranch size={12} />
        REPOPILOT AI · ACTIVITY MANAGEMENT
      </div>
    </div>
  );
}

export default HistoryPage;
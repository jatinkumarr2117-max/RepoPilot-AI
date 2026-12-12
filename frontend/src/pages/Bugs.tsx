import { useMemo, useState } from 'react';

import {
  Bug,
  Search,
  Filter,
  AlertTriangle,
  ShieldAlert,
  AlertCircle,
  CheckCircle2,
  Clock3,
  ChevronRight,
  X,
  Sparkles,
  FileCode2,
  GitBranch,
  ArrowUpDown,
  Calendar,
  Activity,
  RefreshCw,
} from 'lucide-react';

interface BugReport {
  id: string;
  title: string;
  description: string;
  severity: 'Critical' | 'High' | 'Medium' | 'Low';
  status: 'Open' | 'Investigating' | 'Resolved';
  file: string;
  detected: string;
}

const bugReports: BugReport[] = [];

type SeverityFilter = 'All' | BugReport['severity'];
type StatusFilter = 'All' | BugReport['status'];
type SortOption = 'Newest' | 'Oldest' | 'Severity';

function Bugs() {
  const [search, setSearch] = useState('');
  const [severityFilter, setSeverityFilter] =
    useState<SeverityFilter>('All');
  const [statusFilter, setStatusFilter] =
    useState<StatusFilter>('All');
  const [sortOption, setSortOption] =
    useState<SortOption>('Newest');
  const [selectedBug, setSelectedBug] =
    useState<BugReport | null>(null);

  const filteredBugs = useMemo(() => {
    const query = search.trim().toLowerCase();

    const filtered = bugReports.filter((bug) => {
      const matchesSearch =
        bug.title.toLowerCase().includes(query) ||
        bug.id.toLowerCase().includes(query) ||
        bug.file.toLowerCase().includes(query) ||
        bug.description.toLowerCase().includes(query);

      const matchesSeverity =
        severityFilter === 'All' ||
        bug.severity === severityFilter;

      const matchesStatus =
        statusFilter === 'All' ||
        bug.status === statusFilter;

      return matchesSearch && matchesSeverity && matchesStatus;
    });

    const priority: Record<BugReport['severity'], number> = {
      Critical: 4,
      High: 3,
      Medium: 2,
      Low: 1,
    };

    return [...filtered].sort((a, b) => {
      if (sortOption === 'Severity') {
        return priority[b.severity] - priority[a.severity];
      }

      const dateA = new Date(a.detected).getTime();
      const dateB = new Date(b.detected).getTime();

      return sortOption === 'Newest'
        ? dateB - dateA
        : dateA - dateB;
    });
  }, [search, severityFilter, statusFilter, sortOption]);

  const hasFilters =
    search.trim() !== '' ||
    severityFilter !== 'All' ||
    statusFilter !== 'All';

  const clearFilters = () => {
    setSearch('');
    setSeverityFilter('All');
    setStatusFilter('All');
    setSortOption('Newest');
  };

  const severityCards = [
    {
      title: 'Critical Issues',
      icon: ShieldAlert,
      description: 'Awaiting detection data',
    },
    {
      title: 'High Severity',
      icon: AlertTriangle,
      description: 'Awaiting detection data',
    },
    {
      title: 'Medium Severity',
      icon: AlertCircle,
      description: 'Awaiting detection data',
    },
    {
      title: 'Resolved Issues',
      icon: CheckCircle2,
      description: 'Awaiting resolution data',
    },
  ];

  const severityStyle = (severity: BugReport['severity']) => {
    switch (severity) {
      case 'Critical':
        return 'border-[#B14A62]/50 bg-[#8B263D]/25 text-[#E6A1AF]';
      case 'High':
        return 'border-[#B14A62]/30 bg-[#8B263D]/15 text-[#E6A1AF]';
      case 'Medium':
        return 'border-[#D8B7A0]/25 bg-[#D8B7A0]/10 text-[#D8B7A0]';
      case 'Low':
        return 'border-white/10 bg-white/5 text-[#B98A91]';
    }
  };

  const statusStyle = (status: BugReport['status']) => {
    switch (status) {
      case 'Open':
        return 'text-[#E6A1AF]';
      case 'Investigating':
        return 'text-[#D8B7A0]';
      case 'Resolved':
        return 'text-[#B98A91]';
    }
  };

  return (
    <div className="mx-auto w-full max-w-[1500px] space-y-7 text-[#F4EBDD]">

      {/* HEADER */}
      <section>
        <div className="mb-3 flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.2em] text-[#B98A91]">
          <span className="h-2 w-2 rounded-full bg-[#B14A62]" />
          Workspace / Bug Reports
        </div>

        <div className="flex flex-col justify-between gap-4 lg:flex-row lg:items-end">
          <div>
            <h1 className="text-3xl font-semibold tracking-tight sm:text-4xl">
              Bug <span className="text-[#B14A62]">Reports</span>
            </h1>

            <p className="mt-2 max-w-xl text-sm leading-6 text-[#B98A91]">
              Monitor detected code issues, inspect severity levels,
              and track the resolution process.
            </p>
          </div>

          <div className="flex items-center gap-2 rounded-xl border border-[#B14A62]/20 bg-[#351923]/60 px-4 py-3">
            <Sparkles size={17} className="text-[#D8B7A0]" />
            <span className="text-xs text-[#B98A91]">
              AI Bug Detection
            </span>
            <span className="rounded-md bg-[#8B263D]/20 px-2 py-1 text-[10px] font-semibold text-[#D8B7A0]">
              API PENDING
            </span>
          </div>
        </div>
      </section>

      {/* STATISTICS */}
      <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {severityCards.map((card) => {
          const Icon = card.icon;

          return (
            <div key={card.title} className="glass-panel rounded-2xl p-5">
              <div className="flex items-center justify-between">
                <span className="text-sm text-[#B98A91]">
                  {card.title}
                </span>

                <div className="rounded-xl border border-[#B14A62]/20 bg-[#8B263D]/10 p-3">
                  <Icon size={19} className="text-[#D8B7A0]" />
                </div>
              </div>

              <h2 className="mt-5 text-3xl font-semibold">—</h2>

              <p className="mt-2 text-xs text-[#B98A91]">
                {card.description}
              </p>
            </div>
          );
        })}
      </section>

      {/* DETECTED ISSUES */}
      <section className="glass-panel overflow-hidden rounded-2xl">
        <div className="flex flex-col justify-between gap-4 border-b border-[#B14A62]/15 p-5 lg:flex-row lg:items-center">
          <div>
            <h2 className="text-lg font-semibold">Detected Issues</h2>
            <p className="mt-1 text-xs text-[#B98A91]">
              Review and manage repository bug reports
            </p>
          </div>

          <span className="w-fit rounded-lg border border-[#B14A62]/20 bg-[#8B263D]/10 px-3 py-2 text-xs text-[#D8B7A0]">
            {filteredBugs.length} matching issues
          </span>
        </div>

        {/* FILTERS */}
        <div className="grid grid-cols-1 gap-3 border-b border-[#B14A62]/10 p-5 sm:grid-cols-2 xl:grid-cols-4">
          <div className="relative">
            <Search
              size={17}
              className="absolute left-3 top-1/2 -translate-y-1/2 text-[#B98A91]"
            />

            <input
              type="text"
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Search title, ID or file..."
              className="w-full rounded-xl border border-[#B14A62]/20 bg-[#160A0F]/70 py-3 pl-10 pr-4 text-sm text-[#F4EBDD] outline-none placeholder:text-[#B98A91]/60 focus:border-[#B14A62]"
            />
          </div>

          <div className="relative">
            <Filter
              size={16}
              className="absolute left-3 top-1/2 -translate-y-1/2 text-[#B98A91]"
            />

            <select
              value={severityFilter}
              onChange={(event) =>
                setSeverityFilter(event.target.value as SeverityFilter)
              }
              className="w-full appearance-none rounded-xl border border-[#B14A62]/20 bg-[#160A0F] py-3 pl-9 pr-4 text-sm text-[#B98A91] outline-none focus:border-[#B14A62]"
            >
              <option value="All">All Severities</option>
              <option value="Critical">Critical</option>
              <option value="High">High</option>
              <option value="Medium">Medium</option>
              <option value="Low">Low</option>
            </select>
          </div>

          <div className="relative">
            <Activity
              size={16}
              className="absolute left-3 top-1/2 -translate-y-1/2 text-[#B98A91]"
            />

            <select
              value={statusFilter}
              onChange={(event) =>
                setStatusFilter(event.target.value as StatusFilter)
              }
              className="w-full appearance-none rounded-xl border border-[#B14A62]/20 bg-[#160A0F] py-3 pl-9 pr-4 text-sm text-[#B98A91] outline-none focus:border-[#B14A62]"
            >
              <option value="All">All Statuses</option>
              <option value="Open">Open</option>
              <option value="Investigating">Investigating</option>
              <option value="Resolved">Resolved</option>
            </select>
          </div>

          <div className="relative">
            <ArrowUpDown
              size={16}
              className="absolute left-3 top-1/2 -translate-y-1/2 text-[#B98A91]"
            />

            <select
              value={sortOption}
              onChange={(event) =>
                setSortOption(event.target.value as SortOption)
              }
              className="w-full appearance-none rounded-xl border border-[#B14A62]/20 bg-[#160A0F] py-3 pl-9 pr-4 text-sm text-[#B98A91] outline-none focus:border-[#B14A62]"
            >
              <option value="Newest">Newest First</option>
              <option value="Oldest">Oldest First</option>
              <option value="Severity">Highest Severity</option>
            </select>
          </div>
        </div>

        {/* CLEAR FILTERS */}
        {hasFilters && (
          <div className="flex items-center justify-between border-b border-[#B14A62]/10 px-5 py-3">
            <span className="text-xs text-[#B98A91]">
              Filters are active
            </span>

            <button
              type="button"
              onClick={clearFilters}
              className="text-xs font-medium text-[#D8B7A0] hover:text-[#F4EBDD]"
            >
              Clear filters
            </button>
          </div>
        )}

        {/* EMPTY STATE */}
        {filteredBugs.length === 0 && (
          <div className="flex flex-col items-center px-5 py-16 text-center sm:py-20">
            <div className="mb-6 rounded-2xl border border-[#B14A62]/25 bg-[#351923] p-5">
              <Bug size={40} className="text-[#D8B7A0]" />
            </div>

            <h3 className="text-lg font-semibold">
              {hasFilters ? 'No matching issues' : 'No bug reports available'}
            </h3>

            <p className="mt-2 max-w-sm text-sm leading-6 text-[#B98A91]">
              {hasFilters
                ? 'Try changing your search or filters to find matching issues.'
                : 'Bug reports will appear here after the AI detection engine analyzes a connected repository.'}
            </p>

            {hasFilters ? (
              <button
                type="button"
                onClick={clearFilters}
                className="mt-5 rounded-xl border border-[#B14A62]/30 bg-[#8B263D]/20 px-4 py-2.5 text-xs font-medium text-[#D8B7A0] hover:bg-[#8B263D]/40"
              >
                Clear all filters
              </button>
            ) : (
              <div className="mt-6 flex items-center gap-2 rounded-xl border border-[#B14A62]/15 bg-[#160A0F]/60 px-4 py-3 text-xs text-[#B98A91]">
                <Clock3 size={15} />
                Waiting for backend integration
              </div>
            )}
          </div>
        )}

        {/* BUG LIST */}
        {filteredBugs.length > 0 && (
          <div className="divide-y divide-[#B14A62]/10">
            {filteredBugs.map((bug) => (
              <button
                key={bug.id}
                type="button"
                onClick={() => setSelectedBug(bug)}
                className="flex w-full flex-col gap-4 p-5 text-left transition hover:bg-[#8B263D]/5 sm:flex-row sm:items-center sm:justify-between"
              >
                <div className="flex min-w-0 items-center gap-4">
                  <div className="rounded-xl border border-[#B14A62]/20 bg-[#351923] p-3">
                    <Bug size={20} className="text-[#D8B7A0]" />
                  </div>

                  <div className="min-w-0">
                    <h3 className="truncate text-sm font-semibold">
                      {bug.title}
                    </h3>

                    <p className="mt-1 text-xs text-[#B98A91]">
                      {bug.id} · {bug.file}
                    </p>
                  </div>
                </div>

                <div className="flex flex-wrap items-center gap-3">
                  <span
                    className={`rounded-lg border px-3 py-1.5 text-[10px] font-semibold ${severityStyle(bug.severity)}`}
                  >
                    {bug.severity}
                  </span>

                  <span className={`text-xs ${statusStyle(bug.status)}`}>
                    {bug.status}
                  </span>

                  <ChevronRight size={17} className="text-[#B98A91]" />
                </div>
              </button>
            ))}
          </div>
        )}
      </section>

      {/* DETECTION PIPELINE */}
      <section className="glass-panel rounded-2xl p-5 sm:p-6">
        <div className="flex items-center gap-3">
          <div className="rounded-xl bg-[#8B263D]/15 p-3">
            <ShieldAlert size={21} className="text-[#D8B7A0]" />
          </div>

          <div>
            <h2 className="font-semibold">Detection Pipeline</h2>
            <p className="mt-1 text-xs text-[#B98A91]">
              How RepoPilot AI processes code issues
            </p>
          </div>
        </div>

        <div className="mt-6 grid grid-cols-1 gap-3 sm:grid-cols-3">
          {[
            {
              title: 'Code Scanning',
              description: 'Inspect repository files and structure.',
              icon: FileCode2,
            },
            {
              title: 'Issue Classification',
              description: 'Identify and classify potential defects.',
              icon: AlertTriangle,
            },
            {
              title: 'Resolution Tracking',
              description: 'Track issues through the review process.',
              icon: CheckCircle2,
            },
          ].map((stage, index) => {
            const Icon = stage.icon;

            return (
              <div
                key={stage.title}
                className="rounded-xl border border-[#B14A62]/15 bg-[#160A0F]/50 p-4"
              >
                <div className="mb-4 flex items-center justify-between">
                  <span className="text-xs font-semibold text-[#D8B7A0]">
                    STAGE 0{index + 1}
                  </span>

                  <Icon size={17} className="text-[#D8B7A0]" />
                </div>

                <h3 className="text-sm font-medium">{stage.title}</h3>

                <p className="mt-2 text-xs leading-5 text-[#B98A91]">
                  {stage.description}
                </p>
              </div>
            );
          })}
        </div>
      </section>

      {/* BACKEND STATUS */}
      <section className="flex flex-col gap-3 rounded-2xl border border-[#B14A62]/20 bg-[#351923]/50 p-5 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex items-center gap-3">
          <div className="rounded-xl bg-[#8B263D]/20 p-3">
            <RefreshCw size={19} className="text-[#D8B7A0]" />
          </div>

          <div>
            <h3 className="text-sm font-semibold">Bug Detection Service</h3>
            <p className="mt-1 text-xs text-[#B98A91]">
              Live issue detection will be available after API integration.
            </p>
          </div>
        </div>

        <span className="flex w-fit items-center gap-2 rounded-lg border border-[#B14A62]/20 px-3 py-2 text-xs text-[#D8B7A0]">
          <AlertCircle size={14} />
          Not connected
        </span>
      </section>

      {/* BUG DETAILS MODAL */}
      {selectedBug && (
        <div
          className="fixed inset-0 z-[100] flex items-center justify-center bg-black/70 p-4 backdrop-blur-sm"
          onClick={() => setSelectedBug(null)}
        >
          <div
            role="dialog"
            aria-modal="true"
            aria-labelledby="bug-modal-title"
            className="glass-panel w-full max-w-lg rounded-2xl border border-[#B14A62]/25 p-6"
            onClick={(event) => event.stopPropagation()}
          >
            <div className="flex items-start justify-between">
              <div>
                <span
                  className={`rounded-lg border px-3 py-1.5 text-[10px] font-semibold ${severityStyle(selectedBug.severity)}`}
                >
                  {selectedBug.severity}
                </span>

                <h2
                  id="bug-modal-title"
                  className="mt-4 text-xl font-semibold"
                >
                  {selectedBug.title}
                </h2>

                <p className="mt-2 text-xs text-[#B98A91]">
                  {selectedBug.id}
                </p>
              </div>

              <button
                type="button"
                onClick={() => setSelectedBug(null)}
                aria-label="Close bug details"
                className="rounded-lg p-2 text-[#B98A91] hover:bg-[#8B263D]/20"
              >
                <X size={20} />
              </button>
            </div>

            <p className="mt-6 text-sm leading-6 text-[#B98A91]">
              {selectedBug.description}
            </p>

            <div className="mt-6 space-y-4 rounded-xl border border-[#B14A62]/15 bg-[#160A0F]/60 p-4">
              <div className="flex items-center gap-3 text-sm">
                <FileCode2 size={16} className="text-[#D8B7A0]" />
                <span>{selectedBug.file}</span>
              </div>

              <div className="flex items-center gap-3 text-sm">
                <GitBranch size={16} className="text-[#D8B7A0]" />
                <span>{selectedBug.status}</span>
              </div>

              <div className="flex items-center gap-3 text-sm">
                <Calendar size={16} className="text-[#D8B7A0]" />
                <span>{selectedBug.detected}</span>
              </div>
            </div>

            <button
              type="button"
              onClick={() => setSelectedBug(null)}
              className="mt-6 w-full rounded-xl bg-[#8B263D] py-3 text-sm font-semibold transition hover:bg-[#B14A62]"
            >
              Close Details
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

export default Bugs;
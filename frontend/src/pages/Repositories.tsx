import { useEffect, useMemo, useState } from 'react';

import {
  Search,
  Plus,
  FolderGit2,
  GitBranch,
  Activity,
  Clock3,
  Code2,
  X,
  GitFork,
  ShieldCheck,
  ArrowUpRight,
  LockKeyhole,
  AlertCircle,
} from 'lucide-react';

interface Repository {
  id: string;
  name: string;
  description: string;
  language: string;
  branch: string;
  updated: string;
  provider: 'github' | 'gitlab';
  status: 'connected' | 'syncing' | 'error';
  visibility: 'public' | 'private';
}

export default function Repositories() {
  const [search, setSearch] = useState('');
  const [showConnect, setShowConnect] = useState(false);

  // Repository data will be loaded from the backend.
  const [repositories] = useState<Repository[]>([]);

  useEffect(() => {
    if (!showConnect) return;

    const handleEscape = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        setShowConnect(false);
      }
    };

    window.addEventListener('keydown', handleEscape);

    return () => {
      window.removeEventListener('keydown', handleEscape);
    };
  }, [showConnect]);

  const filteredRepositories = useMemo(() => {
    const query = search.trim().toLowerCase();

    if (!query) return repositories;

    return repositories.filter((repo) =>
      `${repo.name} ${repo.description} ${repo.language}`
        .toLowerCase()
        .includes(query)
    );
  }, [repositories, search]);

  const statistics = [
    {
      label: 'Total Repositories',
      value: repositories.length,
      icon: FolderGit2,
      description: 'Connected codebases',
    },
    {
      label: 'Active Connections',
      value: repositories.filter(
        (repo) => repo.status === 'connected'
      ).length,
      icon: GitBranch,
      description: 'Available repositories',
    },
    {
      label: 'Analyses Completed',
      value: 0,
      icon: Activity,
      description: 'AI analysis activity',
    },
  ];

  const openConnectModal = () => setShowConnect(true);
  const closeConnectModal = () => setShowConnect(false);

  return (
    <div className="mx-auto w-full max-w-[1500px] space-y-7 text-[#F4EBDD]">

      {/* PAGE HEADER */}
      <div className="flex flex-col justify-between gap-5 sm:flex-row sm:items-center">
        <div>
          <div className="mb-2 flex items-center gap-2 text-xs uppercase tracking-[0.25em] text-[#B98A91]">
            <GitFork size={14} />
            Codebase Management
          </div>

          <h1 className="text-3xl font-semibold tracking-tight">
            Repositories
          </h1>

          <p className="mt-2 max-w-xl text-sm text-[#B98A91]">
            Connect and manage your codebases for intelligent
            investigation and analysis.
          </p>
        </div>

        <button
          onClick={openConnectModal}
          className="flex items-center justify-center gap-2 rounded-xl bg-[#8B263D] px-5 py-3 text-sm font-medium text-[#F4EBDD] transition hover:bg-[#A43850]"
        >
          <Plus size={17} />
          Connect Repository
        </button>
      </div>

      {/* STATISTICS */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">
        {statistics.map((stat) => {
          const Icon = stat.icon;

          return (
            <div
              key={stat.label}
              className="rounded-2xl border border-[#5B1728]/60 bg-[#260D17]/80 p-5"
            >
              <div className="flex items-center justify-between">
                <div className="rounded-xl bg-[#5B1728]/40 p-3">
                  <Icon size={20} className="text-[#D8B7A0]" />
                </div>

                <span className="text-2xl font-semibold">
                  {stat.value}
                </span>
              </div>

              <h3 className="mt-5 text-sm font-medium">
                {stat.label}
              </h3>

              <p className="mt-1 text-xs text-[#B98A91]">
                {stat.description}
              </p>
            </div>
          );
        })}
      </div>

      {/* SEARCH AND FILTER */}
      <div className="flex flex-col gap-3 sm:flex-row">
        <div className="relative flex-1">
          <Search
            size={18}
            className="absolute left-4 top-1/2 -translate-y-1/2 text-[#B98A91]"
          />

          <input
            type="text"
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            placeholder="Search repositories..."
            className="w-full rounded-xl border border-[#5B1728]/60 bg-[#260D17]/80 py-3 pl-11 pr-4 text-sm text-[#F4EBDD] outline-none transition placeholder:text-[#B98A91]/60 focus:border-[#B14A62]"
          />
        </div>
      </div>

      {/* REPOSITORY LIST */}
      <div className="rounded-2xl border border-[#5B1728]/60 bg-[#260D17]/70">

        <div className="flex flex-col justify-between gap-3 border-b border-[#5B1728]/50 p-5 sm:flex-row sm:items-center">
          <div>
            <h2 className="font-semibold">
              Connected Repositories
            </h2>

            <p className="mt-1 text-xs text-[#B98A91]">
              Your connected codebases appear here.
            </p>
          </div>

          <span className="w-fit rounded-lg border border-[#5B1728] bg-[#351923] px-3 py-1.5 text-xs text-[#D8B7A0]">
            {filteredRepositories.length} repositories
          </span>
        </div>

        {filteredRepositories.length === 0 ? (
          <div className="flex flex-col items-center justify-center px-5 py-16 text-center">

            <div className="mb-5 rounded-2xl border border-[#5B1728]/60 bg-[#351923] p-5">
              {search ? (
                <Search size={30} className="text-[#D8B7A0]" />
              ) : (
                <FolderGit2 size={30} className="text-[#D8B7A0]" />
              )}
            </div>

            <h3 className="text-lg font-semibold">
              {search
                ? 'No repositories found'
                : 'No repositories connected'}
            </h3>

            <p className="mt-2 max-w-md text-sm leading-6 text-[#B98A91]">
              {search
                ? 'Try another search term to find a repository.'
                : 'Connect your GitHub or GitLab account to start managing your repositories with RepoPilot AI.'}
            </p>

            {!search && (
              <button
                onClick={openConnectModal}
                className="mt-6 flex items-center gap-2 rounded-xl bg-[#8B263D] px-5 py-3 text-sm font-medium transition hover:bg-[#A43850]"
              >
                <Plus size={16} />
                Connect Your First Repository
              </button>
            )}
          </div>
        ) : (
          <div className="divide-y divide-[#5B1728]/40">
            {filteredRepositories.map((repo) => (
              <div
                key={repo.id}
                className="flex flex-col justify-between gap-4 p-5 transition hover:bg-[#351923]/50 sm:flex-row sm:items-center"
              >
                <div className="flex items-start gap-4">
                  <div className="rounded-xl bg-[#351923] p-3">
                    <FolderGit2 size={22} className="text-[#D8B7A0]" />
                  </div>

                  <div>
                    <h3 className="font-medium">
                      {repo.name}
                    </h3>

                    <p className="mt-1 text-sm text-[#B98A91]">
                      {repo.description || 'No description available'}
                    </p>

                    <div className="mt-3 flex flex-wrap items-center gap-3 text-xs text-[#B98A91]">
                      <span className="flex items-center gap-1">
                        <Code2 size={13} />
                        {repo.language}
                      </span>

                      <span className="flex items-center gap-1">
                        <GitBranch size={13} />
                        {repo.branch}
                      </span>

                      <span className="flex items-center gap-1">
                        <Clock3 size={13} />
                        {repo.updated}
                      </span>
                    </div>
                  </div>
                </div>

                <div className="flex items-center gap-3">
                  <span className="rounded-lg border border-[#5B1728] bg-[#351923] px-3 py-1.5 text-xs capitalize text-[#D8B7A0]">
                    {repo.status}
                  </span>

                  <ArrowUpRight size={17} className="text-[#B98A91]" />
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* CONNECTION INFORMATION */}
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">

        <div className="rounded-2xl border border-[#5B1728]/60 bg-[#260D17]/70 p-5">
          <div className="flex items-center gap-3">
            <div className="rounded-xl bg-[#351923] p-3">
              <ShieldCheck size={20} className="text-[#D8B7A0]" />
            </div>

            <div>
              <h3 className="text-sm font-semibold">
                Secure Connections
              </h3>

              <p className="mt-1 text-xs text-[#B98A91]">
                Repository access will be handled through secure authorization.
              </p>
            </div>
          </div>
        </div>

        <div className="rounded-2xl border border-[#5B1728]/60 bg-[#260D17]/70 p-5">
          <div className="flex items-center gap-3">
            <div className="rounded-xl bg-[#351923] p-3">
              <Activity size={20} className="text-[#D8B7A0]" />
            </div>

            <div>
              <h3 className="text-sm font-semibold">
                AI-Powered Analysis
              </h3>

              <p className="mt-1 text-xs text-[#B98A91]">
                Connected repositories can be analyzed once backend integration is ready.
              </p>
            </div>
          </div>
        </div>

      </div>

      {/* CONNECT REPOSITORY MODAL */}
      {showConnect && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4 backdrop-blur-sm"
          onMouseDown={(event) => {
            if (event.target === event.currentTarget) {
              closeConnectModal();
            }
          }}
        >
          <div className="w-full max-w-md rounded-2xl border border-[#8B263D]/50 bg-[#1C0B12] p-6 shadow-2xl">

            <div className="mb-6 flex items-center justify-between">
              <div>
                <h2 className="text-xl font-semibold">
                  Connect Repository
                </h2>

                <p className="mt-1 text-xs text-[#B98A91]">
                  Choose your source code provider.
                </p>
              </div>

              <button
                onClick={closeConnectModal}
                className="rounded-lg p-2 text-[#B98A91] transition hover:bg-[#351923] hover:text-[#F4EBDD]"
                aria-label="Close modal"
              >
                <X size={19} />
              </button>
            </div>

            {/* GITHUB */}
            <div className="mb-4 rounded-xl border border-[#5B1728]/60 bg-[#260D17] p-4">
              <div className="flex items-center gap-3">
                <GitFork size={25} className="text-[#D8B7A0]" />

                <div className="flex-1">
                  <h3 className="text-sm font-semibold">
                    GitHub
                  </h3>

                  <p className="mt-1 text-xs text-[#B98A91]">
                    Connect repositories from GitHub.
                  </p>
                </div>

                <LockKeyhole size={17} className="text-[#B98A91]" />
              </div>

              <button
                disabled
                className="mt-4 w-full cursor-not-allowed rounded-lg border border-[#5B1728] bg-[#351923] px-4 py-2.5 text-sm text-[#B98A91] opacity-70"
              >
                OAuth Integration Pending
              </button>
            </div>

            {/* GITLAB */}
            <div className="mb-5 rounded-xl border border-[#5B1728]/60 bg-[#260D17] p-4">
              <div className="flex items-center gap-3">
                <GitBranch size={25} className="text-[#D8B7A0]" />

                <div className="flex-1">
                  <h3 className="text-sm font-semibold">
                    GitLab
                  </h3>

                  <p className="mt-1 text-xs text-[#B98A91]">
                    Connect repositories from GitLab.
                  </p>
                </div>

                <LockKeyhole size={17} className="text-[#B98A91]" />
              </div>

              <button
                disabled
                className="mt-4 w-full cursor-not-allowed rounded-lg border border-[#5B1728] bg-[#351923] px-4 py-2.5 text-sm text-[#B98A91] opacity-70"
              >
                Integration Pending
              </button>
            </div>

            {/* BACKEND STATUS */}
            <div className="flex items-start gap-3 rounded-xl border border-[#8B263D]/30 bg-[#351923]/60 p-3">
              <AlertCircle
                size={17}
                className="mt-0.5 shrink-0 text-[#D8B7A0]"
              />

              <p className="text-xs leading-5 text-[#B98A91]">
                Repository authorization will become available after the backend OAuth integration is completed.
              </p>
            </div>

            <button
              onClick={closeConnectModal}
              className="mt-5 w-full rounded-xl border border-[#5B1728] py-3 text-sm text-[#D8B7A0] transition hover:bg-[#351923]"
            >
              Close
            </button>

          </div>
        </div>
      )}

    </div>
  );
}
import { useState } from 'react';
import {
  GitPullRequest,
  FileCode2,
  GitBranch,
  ShieldCheck,
  Clock3,
  CheckCircle2,
  XCircle,
  ArrowRight,
  Sparkles,
  Code2,
  Lock,
  Search,
  ChevronDown,
  ChevronUp,
  Columns2,
  AlignLeft,
  AlertCircle,
} from 'lucide-react';

type DiffMode = 'split' | 'unified';

export default function Changes() {
  const [diffMode, setDiffMode] = useState<DiffMode>('split');
  const [isExpanded, setIsExpanded] = useState(false);
  const [search, setSearch] = useState('');

  const stats = [
    {
      label: 'Proposed Patches',
      value: '0',
      icon: GitPullRequest,
      description: 'Awaiting review',
    },
    {
      label: 'Approved Changes',
      value: '0',
      icon: CheckCircle2,
      description: 'Successfully approved',
    },
    {
      label: 'Rejected Changes',
      value: '0',
      icon: XCircle,
      description: 'Rejected patches',
    },
    {
      label: 'Pending Review',
      value: '0',
      icon: Clock3,
      description: 'Waiting for approval',
    },
  ];

  return (
    <div className="min-h-screen space-y-7 bg-[#160A0F] p-5 text-[#F4EBDD] md:p-8">

      {/* HEADER */}
      <div className="flex flex-col justify-between gap-5 md:flex-row md:items-center">
        <div>
          <div className="mb-2 flex items-center gap-2 text-sm text-[#B98A91]">
            <GitBranch size={15} />
            <span>Development / Changes</span>
          </div>

          <h1 className="text-3xl font-bold tracking-tight">
            Code Changes
          </h1>

          <p className="mt-2 text-sm text-[#B98A91]">
            Review, inspect and manage AI-proposed code modifications.
          </p>
        </div>

        <div className="flex items-center gap-2 rounded-xl border border-[#713044] bg-[#260D17] px-4 py-3 text-sm">
          <ShieldCheck size={18} className="text-[#D8B7A0]" />
          <span className="text-[#F4EBDD]">
            Human approval required
          </span>
        </div>
      </div>

      {/* STATISTICS */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {stats.map((stat) => {
          const Icon = stat.icon;

          return (
            <div
              key={stat.label}
              className="rounded-2xl border border-[#542333] bg-[#260D17] p-5 transition hover:border-[#8B263D]"
            >
              <div className="flex items-center justify-between">
                <p className="text-sm text-[#B98A91]">
                  {stat.label}
                </p>

                <div className="rounded-xl bg-[#5B1728]/40 p-2">
                  <Icon size={19} className="text-[#D8B7A0]" />
                </div>
              </div>

              <h2 className="mt-4 text-3xl font-bold">
                {stat.value}
              </h2>

              <p className="mt-1 text-xs text-[#B98A91]">
                {stat.description}
              </p>
            </div>
          );
        })}
      </div>

      {/* PROPOSED PATCHES */}
      <section className="overflow-hidden rounded-2xl border border-[#542333] bg-[#260D17]">

        <div className="flex flex-col justify-between gap-4 border-b border-[#542333] p-5 sm:flex-row sm:items-center">
          <div className="flex items-center gap-3">
            <div className="rounded-xl bg-[#5B1728]/40 p-2.5">
              <FileCode2 size={21} className="text-[#D8B7A0]" />
            </div>

            <div>
              <h2 className="font-semibold">Proposed Patches</h2>
              <p className="mt-1 text-xs text-[#B98A91]">
                AI-generated code modifications
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2 rounded-lg border border-[#713044] px-3 py-2 text-xs text-[#B98A91]">
            <span className="h-2 w-2 rounded-full bg-[#B98A91]" />
            Waiting for backend data
          </div>
        </div>

        <div className="p-6">
          <div className="flex min-h-[240px] flex-col items-center justify-center text-center">

            <div className="mb-5 rounded-2xl border border-[#713044] bg-[#351923] p-5">
              <GitPullRequest size={35} className="text-[#D8B7A0]" />
            </div>

            <h3 className="text-lg font-semibold">
              No proposed patches yet
            </h3>

            <p className="mt-2 max-w-md text-sm leading-6 text-[#B98A91]">
              When the AI investigation system generates code
              modifications, they will appear here for review and approval.
            </p>

            <div className="mt-5 flex items-center gap-2 rounded-lg border border-[#542333] bg-[#351923]/50 px-4 py-2 text-xs text-[#B98A91]">
              <AlertCircle size={15} />
              Backend integration pending
            </div>
          </div>
        </div>
      </section>

      {/* CODE COMPARISON */}
      <section className="overflow-hidden rounded-2xl border border-[#542333] bg-[#260D17]">

        <div className="flex flex-col justify-between gap-4 border-b border-[#542333] p-5 lg:flex-row lg:items-center">

          <div>
            <div className="flex items-center gap-2">
              <Code2 size={20} className="text-[#D8B7A0]" />
              <h2 className="font-semibold">Code Comparison</h2>
            </div>

            <p className="mt-1 text-xs text-[#B98A91]">
              Inspect differences between original and proposed code.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">

            <button
              onClick={() => setDiffMode('split')}
              className={`flex items-center gap-2 rounded-lg border px-3 py-2 text-xs transition ${
                diffMode === 'split'
                  ? 'border-[#B14A62] bg-[#5B1728] text-white'
                  : 'border-[#713044] text-[#B98A91] hover:bg-[#351923]'
              }`}
            >
              <Columns2 size={15} />
              Split View
            </button>

            <button
              onClick={() => setDiffMode('unified')}
              className={`flex items-center gap-2 rounded-lg border px-3 py-2 text-xs transition ${
                diffMode === 'unified'
                  ? 'border-[#B14A62] bg-[#5B1728] text-white'
                  : 'border-[#713044] text-[#B98A91] hover:bg-[#351923]'
              }`}
            >
              <AlignLeft size={15} />
              Unified View
            </button>

            <button
              onClick={() => setIsExpanded(!isExpanded)}
              className="rounded-lg border border-[#713044] p-2 text-[#B98A91] transition hover:bg-[#351923]"
              title={isExpanded ? 'Collapse' : 'Expand'}
            >
              {isExpanded ? (
                <ChevronUp size={17} />
              ) : (
                <ChevronDown size={17} />
              )}
            </button>
          </div>
        </div>

        {/* SEARCH */}
        <div className="border-b border-[#542333] p-4">
          <div className="relative">
            <Search
              size={17}
              className="absolute left-3 top-1/2 -translate-y-1/2 text-[#B98A91]"
            />

            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search code differences..."
              disabled
              className="w-full cursor-not-allowed rounded-xl border border-[#542333] bg-[#160A0F] py-3 pl-10 pr-4 text-sm text-[#F4EBDD] opacity-60 outline-none"
            />
          </div>

          <p className="mt-2 text-xs text-[#B98A91]">
            Search will become available when a patch is selected.
          </p>
        </div>

        {/* VIEWER */}
        <div className={`p-5 ${isExpanded ? 'min-h-[500px]' : 'min-h-[300px]'}`}>

          {diffMode === 'split' ? (
            <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">

              {/* BEFORE */}
              <div className="overflow-hidden rounded-xl border border-[#542333]">
                <div className="flex items-center justify-between border-b border-[#542333] bg-[#351923] px-4 py-3">
                  <span className="text-sm font-medium">
                    Original Code
                  </span>

                  <span className="rounded-md bg-[#5B1728]/50 px-2 py-1 text-xs text-[#D8B7A0]">
                    Before
                  </span>
                </div>

                <div className="flex min-h-[200px] items-center justify-center bg-[#160A0F] p-5 text-center">
                  <div>
                    <FileCode2
                      size={27}
                      className="mx-auto text-[#713044]"
                    />
                    <p className="mt-3 text-sm text-[#B98A91]">
                      Original code will appear here.
                    </p>
                  </div>
                </div>
              </div>

              {/* AFTER */}
              <div className="overflow-hidden rounded-xl border border-[#542333]">
                <div className="flex items-center justify-between border-b border-[#542333] bg-[#351923] px-4 py-3">
                  <span className="text-sm font-medium">
                    Proposed Code
                  </span>

                  <span className="rounded-md bg-[#5B1728]/50 px-2 py-1 text-xs text-[#D8B7A0]">
                    After
                  </span>
                </div>

                <div className="flex min-h-[200px] items-center justify-center bg-[#160A0F] p-5 text-center">
                  <div>
                    <Sparkles
                      size={27}
                      className="mx-auto text-[#B14A62]"
                    />
                    <p className="mt-3 text-sm text-[#B98A91]">
                      Proposed code will appear here.
                    </p>
                  </div>
                </div>
              </div>
            </div>
          ) : (
            <div className="flex min-h-[200px] flex-col items-center justify-center rounded-xl border border-[#542333] bg-[#160A0F] p-6 text-center">
              <AlignLeft size={30} className="text-[#B14A62]" />

              <h3 className="mt-3 font-medium">
                Unified Diff Viewer
              </h3>

              <p className="mt-2 max-w-sm text-sm text-[#B98A91]">
                The unified code comparison will appear here after a
                proposed patch is received from the backend.
              </p>
            </div>
          )}
        </div>
      </section>

      {/* REVIEW PROTOCOL */}
      <section className="grid grid-cols-1 gap-5 lg:grid-cols-2">

        <div className="rounded-2xl border border-[#542333] bg-[#260D17] p-5">

          <div className="flex items-center gap-3">
            <div className="rounded-xl bg-[#5B1728]/40 p-2.5">
              <ShieldCheck size={21} className="text-[#D8B7A0]" />
            </div>

            <h2 className="font-semibold">Review Protocol</h2>
          </div>

          <div className="mt-5 space-y-4">

            <div className="flex gap-3">
              <CheckCircle2
                size={18}
                className="mt-0.5 shrink-0 text-[#D8B7A0]"
              />

              <div>
                <p className="text-sm font-medium">
                  Code Inspection
                </p>
                <p className="mt-1 text-xs text-[#B98A91]">
                  Review every proposed modification before approval.
                </p>
              </div>
            </div>

            <div className="flex gap-3">
              <CheckCircle2
                size={18}
                className="mt-0.5 shrink-0 text-[#D8B7A0]"
              />

              <div>
                <p className="text-sm font-medium">
                  Security Validation
                </p>
                <p className="mt-1 text-xs text-[#B98A91]">
                  Check proposed changes for potential security concerns.
                </p>
              </div>
            </div>

            <div className="flex gap-3">
              <CheckCircle2
                size={18}
                className="mt-0.5 shrink-0 text-[#D8B7A0]"
              />

              <div>
                <p className="text-sm font-medium">
                  Human Approval
                </p>
                <p className="mt-1 text-xs text-[#B98A91]">
                  Changes require explicit human authorization.
                </p>
              </div>
            </div>

          </div>
        </div>

        {/* APPROVAL NOTICE */}
        <div className="rounded-2xl border border-[#713044] bg-gradient-to-br from-[#351923] to-[#260D17] p-5">

          <div className="flex items-center gap-3">
            <div className="rounded-xl bg-[#5B1728]/50 p-2.5">
              <Lock size={21} className="text-[#D8B7A0]" />
            </div>

            <h2 className="font-semibold">
              Human Approval Required
            </h2>
          </div>

          <p className="mt-5 text-sm leading-6 text-[#B98A91]">
            RepoPilot AI will not automatically apply proposed code
            modifications. Every patch must be inspected and approved
            by an authorized user before any changes are applied.
          </p>

          <div className="mt-5 rounded-xl border border-[#713044] bg-[#160A0F]/50 p-4">
            <div className="flex items-center gap-2 text-sm font-medium">
              <ShieldCheck size={17} className="text-[#D8B7A0]" />
              Approval workflow protected
            </div>

            <p className="mt-2 text-xs text-[#B98A91]">
              Approval and rejection actions will be enabled after
              backend integration.
            </p>
          </div>

        </div>
      </section>

      {/* FOOTER */}
      <div className="flex flex-col justify-between gap-3 border-t border-[#542333] pt-5 text-xs text-[#B98A91] sm:flex-row sm:items-center">

        <p>
          RepoPilot AI · Code Review System
        </p>

        <div className="flex items-center gap-2">
          <span>Secure review workflow</span>
          <ArrowRight size={14} />
        </div>

      </div>

    </div>
  );
}
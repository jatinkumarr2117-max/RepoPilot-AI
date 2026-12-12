import {
  FlaskConical,
  CheckCircle2,
  XCircle,
  Clock3,
  Activity,
  Terminal,
  FileCode2,
  ShieldCheck,
  ChevronRight,
  RefreshCw,
  CircleDot,
} from 'lucide-react';

function Tests() {
  const testSuites = [
    {
      name: 'Unit Tests',
      description: 'Individual function and component validation',
    },
    {
      name: 'Integration Tests',
      description: 'Interactions between application modules',
    },
    {
      name: 'API Tests',
      description: 'Backend endpoint and response validation',
    },
    {
      name: 'Security Tests',
      description: 'Repository and application security checks',
    },
  ];

  const summaryCards = [
    {
      label: 'Total Tests',
      icon: FlaskConical,
    },
    {
      label: 'Passed',
      icon: CheckCircle2,
    },
    {
      label: 'Failed',
      icon: XCircle,
    },
    {
      label: 'Execution Time',
      icon: Clock3,
    },
  ];

  const pipelineStages = [
    'Repository Preparation',
    'Test Discovery',
    'Test Execution',
    'Result Analysis',
    'Final Validation',
  ];

  return (
    <div className="mx-auto w-full max-w-[1500px] space-y-6 text-[#F4EBDD]">

      {/* HEADER */}
      <section>
        <div className="mb-3 flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.2em] text-[#B98A91]">
          <FlaskConical size={14} />
          Engineering / Validation
        </div>

        <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
          <div>
            <h1 className="text-3xl font-semibold tracking-tight">
              Test <span className="text-[#B14A62]">Results</span>
            </h1>

            <p className="mt-2 max-w-xl text-sm leading-6 text-[#B98A91]">
              Monitor automated tests, validate AI-generated patches
              and inspect execution results.
            </p>
          </div>

          <div className="flex w-fit items-center gap-2 rounded-xl border border-[#B14A62]/20 bg-[#351923]/60 px-4 py-3">
            <span className="h-2 w-2 rounded-full bg-[#D8B7A0]" />

            <span className="text-xs font-medium text-[#D8B7A0]">
              Testing Workspace
            </span>

            <span className="rounded-md bg-[#8B263D]/20 px-2 py-1 text-[10px] font-semibold text-[#D8B7A0]">
              API PENDING
            </span>
          </div>
        </div>
      </section>

      {/* SUMMARY CARDS */}
      <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {summaryCards.map((item) => {
          const Icon = item.icon;

          return (
            <div
              key={item.label}
              className="glass-panel rounded-2xl p-5 transition hover:border-[#B14A62]/30"
            >
              <div className="flex items-center justify-between">
                <p className="text-sm text-[#B98A91]">
                  {item.label}
                </p>

                <div className="rounded-xl border border-[#B14A62]/20 bg-[#8B263D]/10 p-3">
                  <Icon size={19} className="text-[#D8B7A0]" />
                </div>
              </div>

              <h2 className="mt-5 text-3xl font-semibold">
                —
              </h2>

              <p className="mt-2 text-xs text-[#B98A91]">
                Awaiting test execution data
              </p>
            </div>
          );
        })}
      </section>

      {/* EXECUTION OVERVIEW */}
      <section className="grid grid-cols-1 gap-5 xl:grid-cols-3">

        <div className="glass-panel rounded-2xl p-5 xl:col-span-2">
          <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
            <div>
              <h2 className="flex items-center gap-2 font-semibold">
                <Activity size={18} className="text-[#D8B7A0]" />
                Execution Overview
              </h2>

              <p className="mt-1 text-xs text-[#B98A91]">
                Current automated testing pipeline status.
              </p>
            </div>

            <span className="w-fit rounded-lg border border-[#B14A62]/20 bg-[#8B263D]/10 px-3 py-1.5 text-xs text-[#D8B7A0]">
              Not Started
            </span>
          </div>

          <div className="mt-6 rounded-xl border border-dashed border-[#B14A62]/25 bg-[#160A0F]/40 px-5 py-10 text-center">
            <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-2xl border border-[#B14A62]/25 bg-[#8B263D]/10">
              <FlaskConical size={28} className="text-[#D8B7A0]" />
            </div>

            <h3 className="text-lg font-semibold">
              No test executions yet
            </h3>

            <p className="mx-auto mt-2 max-w-sm text-sm leading-6 text-[#B98A91]">
              Once a repository is connected and a testing job is
              initiated, execution metrics and results will appear here.
            </p>

            <div className="mx-auto mt-6 grid max-w-md grid-cols-3 gap-3">
              {['Passed', 'Failed', 'Skipped'].map((label) => (
                <div
                  key={label}
                  className="rounded-xl border border-[#B14A62]/15 bg-[#351923]/50 p-3"
                >
                  <p className="text-xl font-semibold">—</p>

                  <p className="mt-1 text-[10px] text-[#B98A91]">
                    {label}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* PIPELINE STATUS */}
        <div className="glass-panel rounded-2xl p-5">
          <h2 className="flex items-center gap-2 font-semibold">
            <ShieldCheck size={18} className="text-[#D8B7A0]" />
            Testing Pipeline
          </h2>

          <p className="mt-2 text-xs leading-5 text-[#B98A91]">
            Automated validation stages.
          </p>

          <div className="mt-6 space-y-5">
            {pipelineStages.map((stage, index) => (
              <div key={stage} className="flex items-center gap-3">
                <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg border border-[#B14A62]/20 bg-[#8B263D]/10">
                  <CircleDot size={15} className="text-[#B98A91]" />
                </div>

                <div className="min-w-0 flex-1">
                  <p className="text-sm">{stage}</p>

                  <p className="mt-1 text-[10px] text-[#B98A91]">
                    Awaiting execution
                  </p>
                </div>

                <span className="text-[10px] text-[#B98A91]">
                  {String(index + 1).padStart(2, '0')}
                </span>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* TEST SUITES */}
      <section className="glass-panel rounded-2xl p-5">
        <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
          <div>
            <h2 className="flex items-center gap-2 font-semibold">
              <FileCode2 size={18} className="text-[#D8B7A0]" />
              Test Suites
            </h2>

            <p className="mt-1 text-xs text-[#B98A91]">
              Overview of available testing categories.
            </p>
          </div>

          <span className="w-fit rounded-lg border border-[#B14A62]/20 bg-[#8B263D]/10 px-3 py-1.5 text-xs text-[#D8B7A0]">
            4 Categories
          </span>
        </div>

        <div className="mt-5 grid grid-cols-1 gap-3 sm:grid-cols-2">
          {testSuites.map((suite) => (
            <div
              key={suite.name}
              className="group rounded-xl border border-[#B14A62]/15 bg-[#160A0F]/40 p-4 transition hover:border-[#B14A62]/35 hover:bg-[#351923]/50"
            >
              <div className="flex items-start justify-between">
                <div className="rounded-lg border border-[#B14A62]/20 bg-[#8B263D]/10 p-2">
                  <Terminal size={17} className="text-[#D8B7A0]" />
                </div>

                <span className="rounded-md border border-[#B14A62]/15 px-2 py-1 text-[10px] text-[#B98A91]">
                  Waiting
                </span>
              </div>

              <h3 className="mt-4 text-sm font-semibold">
                {suite.name}
              </h3>

              <p className="mt-1 text-xs leading-5 text-[#B98A91]">
                {suite.description}
              </p>

              <div className="mt-4 flex items-center justify-between border-t border-[#B14A62]/10 pt-3">
                <span className="text-xs text-[#B98A91]">
                  Awaiting discovery
                </span>

                <ChevronRight
                  size={16}
                  className="text-[#B98A91] transition group-hover:translate-x-1 group-hover:text-[#D8B7A0]"
                />
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* EXECUTION HISTORY */}
      <section className="glass-panel rounded-2xl p-5">
        <div className="flex items-center justify-between gap-3">
          <div>
            <h2 className="flex items-center gap-2 font-semibold">
              <Clock3 size={18} className="text-[#D8B7A0]" />
              Execution History
            </h2>

            <p className="mt-1 text-xs text-[#B98A91]">
              Previous automated test runs.
            </p>
          </div>

          <RefreshCw size={17} className="text-[#B98A91]" />
        </div>

        <div className="mt-5 flex min-h-[150px] flex-col items-center justify-center rounded-xl border border-dashed border-[#B14A62]/20 bg-[#160A0F]/40 px-5 text-center">
          <Clock3 size={25} className="text-[#B98A91]/60" />

          <p className="mt-3 text-sm font-medium">
            No execution history
          </p>

          <p className="mt-1 text-xs text-[#B98A91]">
            Completed test runs will be recorded here.
          </p>
        </div>
      </section>

      {/* BACKEND STATUS */}
      <section className="flex flex-col gap-3 rounded-2xl border border-[#B14A62]/20 bg-[#351923]/50 p-5 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex items-center gap-3">
          <div className="rounded-xl bg-[#8B263D]/20 p-3">
            <RefreshCw size={19} className="text-[#D8B7A0]" />
          </div>

          <div>
            <h3 className="text-sm font-semibold">
              Testing Service
            </h3>

            <p className="mt-1 text-xs text-[#B98A91]">
              Test execution will be available after API integration.
            </p>
          </div>
        </div>

        <span className="flex w-fit items-center gap-2 rounded-lg border border-[#B14A62]/20 px-3 py-2 text-xs text-[#D8B7A0]">
          <CircleDot size={13} />
          Not Connected
        </span>
      </section>

      {/* FOOTER */}
      <footer className="flex flex-col justify-between gap-2 border-t border-[#B14A62]/10 pt-4 sm:flex-row sm:items-center">
        <p className="text-[11px] text-[#B98A91]/70">
          RepoPilot AI · Automated Testing Engine
        </p>

        <p className="text-[11px] text-[#B98A91]/70">
          Test execution and reporting workspace
        </p>
      </footer>

    </div>
  );
}

export default Tests;
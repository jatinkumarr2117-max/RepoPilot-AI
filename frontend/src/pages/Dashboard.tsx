import { lazy, Suspense, useState, type ReactNode } from 'react';

import {
  FolderGit2,
  Bot,
  Bug,
  GitPullRequest,
  ArrowRight,
  Plus,
  Sparkles,
  Activity,
  ShieldCheck,
  Zap,
  Clock3,
  Code2,
  CheckCircle2,
  GitBranch,
  ChevronDown,
  ChevronUp,
  ScanEye,
} from 'lucide-react';

import { motion, AnimatePresence } from 'framer-motion';

// Load the 3D visualization only when it is needed.
const Scene3D = lazy(() => import('../components/3d/Scene3D'));

const stats = [
  {
    title: 'Repositories',
    value: '0',
    description: 'Connected codebases',
    icon: FolderGit2,
  },
  {
    title: 'Investigations',
    value: '0',
    description: 'AI investigations started',
    icon: Bot,
  },
  {
    title: 'Issues Found',
    value: '0',
    description: 'Issues identified',
    icon: Bug,
  },
  {
    title: 'Code Changes',
    value: '0',
    description: 'Proposed modifications',
    icon: GitPullRequest,
  },
];

const statusItems = [
  {
    title: 'Workspace Status',
    description: 'Ready to connect',
    icon: Activity,
  },
  {
    title: 'Review Process',
    description: 'Human approval required',
    icon: ShieldCheck,
  },
  {
    title: 'AI Platform',
    description: 'Ready for integration',
    icon: Zap,
  },
];

function Reveal({
  children,
  delay = 0,
  className = '',
}: {
  children: ReactNode;
  delay?: number;
  className?: string;
}) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, amount: 0.05 }}
      transition={{ duration: 0.45, delay }}
      className={`min-w-0 ${className}`}
    >
      {children}
    </motion.div>
  );
}

function Dashboard() {
  const [showAnalysis, setShowAnalysis] = useState(false);

  return (
    <div className="app-background relative min-h-full w-full min-w-0 space-y-5 overflow-x-hidden pb-8 sm:space-y-7">

      {/* BACKGROUND LIGHTING */}
      <div className="pointer-events-none absolute -left-32 top-20 h-72 w-72 rounded-full bg-[#8B263D]/10 blur-[110px] sm:h-96 sm:w-96" />

      <div className="pointer-events-none absolute right-0 top-[550px] h-64 w-64 rounded-full bg-[#D8B7A0]/[0.04] blur-[100px]" />

      {/* HERO SECTION */}
      <motion.section
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6 }}
        className="relative isolate min-w-0 overflow-hidden rounded-2xl border border-[#8B263D]/30 bg-[#260D17] shadow-[0_15px_60px_rgba(0,0,0,0.30)] sm:rounded-3xl"
      >
        <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_85%_50%,rgba(139,38,61,0.25),transparent_50%)]" />

        <div className="pointer-events-none absolute inset-0 opacity-[0.10] [background-image:linear-gradient(rgba(177,74,98,0.30)_1px,transparent_1px),linear-gradient(90deg,rgba(177,74,98,0.30)_1px,transparent_1px)] [background-size:40px_40px]" />

        <div className="relative grid min-w-0 items-center gap-5 px-4 py-6 sm:gap-8 sm:px-7 sm:py-8 md:grid-cols-[1.4fr_0.6fr] md:px-10 md:py-10">

          {/* HERO CONTENT */}
          <div className="min-w-0">

            <div className="mb-4 inline-flex max-w-full items-center gap-2 rounded-full border border-[#B14A62]/30 bg-[#8B263D]/15 px-3 py-2 text-[10px] font-medium tracking-wide text-[#D8B7A0] sm:text-xs">
              <Sparkles size={14} className="shrink-0" />
              AI-POWERED ENGINEERING
              <span className="h-1.5 w-1.5 shrink-0 rounded-full bg-[#D8B7A0] shadow-[0_0_8px_rgba(216,183,160,0.8)]" />
            </div>

            <h1 className="text-[27px] font-bold leading-tight tracking-tight text-[#F4EBDD] sm:text-4xl xl:text-5xl">
              Build smarter.
              <span className="mt-1 block bg-gradient-to-r from-[#B14A62] to-[#D8B7A0] bg-clip-text text-transparent">
                Ship with confidence.
              </span>
            </h1>

            <p className="mt-3 max-w-xl text-xs leading-6 text-[#B98A91] sm:mt-4 sm:text-sm sm:leading-7">
              Analyze repositories, investigate bugs, review AI-proposed
              fixes and validate code from one intelligent workspace.
            </p>

            <div className="mt-5 flex min-w-0 flex-col items-start gap-3 sm:mt-6 sm:flex-row sm:flex-wrap sm:items-center sm:gap-4">

              <motion.button
                type="button"
                whileTap={{ scale: 0.97 }}
                className="inline-flex w-full items-center justify-center gap-2.5 rounded-xl bg-gradient-to-r from-[#5B1728] to-[#B14A62] px-5 py-3 text-xs font-semibold text-[#F4EBDD] shadow-[0_5px_25px_rgba(139,38,61,0.25)] transition-shadow hover:shadow-[0_5px_35px_rgba(139,38,61,0.4)] sm:w-auto sm:text-sm"
              >
                <Plus size={17} />
                Connect Repository
              </motion.button>

              <div className="flex items-center gap-2 text-[11px] text-[#B98A91] sm:text-xs">
                <ShieldCheck size={16} className="shrink-0 text-[#D8B7A0]" />
                Human-controlled workflow
              </div>

            </div>
          </div>

          {/* VISUAL PREVIEW */}
          <div className="relative mx-auto flex min-h-[165px] w-full max-w-[260px] items-center justify-center sm:min-h-[190px]">

            <div className="absolute h-36 w-36 rounded-full border border-[#8B263D]/30 sm:h-44 sm:w-44" />

            <div className="absolute h-28 w-28 rounded-full border border-[#B14A62]/20 sm:h-36 sm:w-36" />

            <div className="absolute h-24 w-24 rounded-full border border-dashed border-[#D8B7A0]/30 sm:h-28 sm:w-28" />

            <div className="absolute h-24 w-24 rounded-full bg-[#8B263D]/20 blur-2xl" />

            <motion.div
              animate={{ rotate: 360 }}
              transition={{ duration: 25, repeat: Infinity, ease: 'linear' }}
              className="relative flex h-20 w-20 items-center justify-center rounded-3xl border border-[#B14A62]/40 bg-[#351923]/90 shadow-[0_0_45px_rgba(139,38,61,0.25)] sm:h-24 sm:w-24"
            >
              <ScanEye size={36} className="text-[#D8B7A0] sm:h-[42px] sm:w-[42px]" />
            </motion.div>

            <div className="absolute right-0 top-3 rounded-lg border border-[#8B263D]/40 bg-[#160A0F]/90 px-2 py-2 text-[9px] text-[#D8B7A0] sm:right-3 sm:text-[10px]">
              SYSTEM SCAN
            </div>

            <div className="absolute bottom-2 left-0 rounded-lg border border-[#8B263D]/40 bg-[#160A0F]/90 px-2 py-2 text-[9px] text-[#B14A62] sm:left-2 sm:text-[10px]">
              CODE INTELLIGENCE
            </div>

          </div>
        </div>

        <div className="h-px w-full bg-gradient-to-r from-transparent via-[#B14A62]/60 to-transparent" />

      </motion.section>

      {/* 3D ANALYSIS */}
      <section className="min-w-0">

        <div className="flex min-w-0 flex-col gap-4 rounded-2xl border border-[#8B263D]/30 bg-[#351923]/80 p-3 sm:flex-row sm:items-center sm:justify-between sm:p-4">

          <div className="flex min-w-0 items-center gap-3">

            <div className="shrink-0 rounded-xl bg-[#8B263D]/20 p-2.5 text-[#D8B7A0] sm:p-3">
              <ScanEye size={22} />
            </div>

            <div className="min-w-0">
              <h2 className="text-xs font-semibold text-[#F4EBDD] sm:text-sm">
                3D Cyber-Forensic Analysis
              </h2>

              <p className="mt-1 text-[10px] text-[#B98A91] sm:text-xs">
                Explore the interactive visualization
              </p>
            </div>

          </div>

          <motion.button
            type="button"
            whileTap={{ scale: 0.96 }}
            onClick={() => setShowAnalysis((previous) => !previous)}
            aria-expanded={showAnalysis}
            className="flex w-full shrink-0 items-center justify-center gap-2 rounded-xl border border-[#B14A62]/40 bg-[#8B263D]/15 px-4 py-2.5 text-xs font-semibold text-[#D8B7A0] transition-all hover:border-[#B14A62] hover:bg-[#8B263D]/25 sm:w-auto"
          >
            {showAnalysis ? (
              <>
                Close Analysis
                <ChevronUp size={16} />
              </>
            ) : (
              <>
                Open 3D Analysis
                <ChevronDown size={16} />
              </>
            )}
          </motion.button>

        </div>

        <AnimatePresence initial={false}>
          {showAnalysis && (
            <motion.div
              key="3d-analysis"
              initial={{ opacity: 0, height: 0, y: -10 }}
              animate={{ opacity: 1, height: 'auto', y: 0 }}
              exit={{ opacity: 0, height: 0, y: -10 }}
              transition={{ duration: 0.4, ease: 'easeInOut' }}
              className="overflow-hidden"
            >

              <div className="mt-3 overflow-hidden rounded-2xl border border-[#8B263D]/40 bg-[#160A0F] shadow-[0_15px_55px_rgba(0,0,0,0.30)] sm:mt-4 sm:rounded-3xl">

                <div className="flex flex-wrap items-center justify-between gap-2 border-b border-white/[0.08] bg-[#260D17] px-3 py-3 sm:px-5 sm:py-4">

                  <div className="flex items-center gap-2">
                    <Activity size={16} className="text-[#B14A62]" />

                    <span className="text-[10px] font-semibold uppercase tracking-widest text-[#F4EBDD] sm:text-xs">
                      Repository Visualization
                    </span>
                  </div>

                  <span className="rounded-lg border border-[#8B263D]/40 bg-[#8B263D]/15 px-2 py-1.5 text-[9px] text-[#D8B7A0] sm:px-3 sm:text-[10px]">
                    3D VISUAL PREVIEW
                  </span>

                </div>

                <div className="relative h-[260px] w-full sm:h-[360px] lg:h-[420px]">

                  <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_center,rgba(139,38,61,0.12),transparent_65%)]" />

                  <Suspense
                    fallback={
                      <div className="flex h-full items-center justify-center text-sm text-[#B98A91]">
                        Loading 3D visualization...
                      </div>
                    }
                  >
                    <Scene3D />
                  </Suspense>

                </div>

                <div className="flex flex-col gap-2 border-t border-white/[0.08] bg-[#260D17] px-3 py-3 sm:flex-row sm:items-center sm:justify-between sm:px-5">

                  <p className="text-[10px] text-[#B98A91] sm:text-xs">
                    Interactive 3D environment
                  </p>

                  <button
                    type="button"
                    onClick={() => setShowAnalysis(false)}
                    className="self-start text-xs font-medium text-[#D8B7A0] transition hover:text-[#F4EBDD] sm:self-auto"
                  >
                    Close visualization
                  </button>

                </div>

              </div>

            </motion.div>
          )}
        </AnimatePresence>

      </section>

      {/* SYSTEM STATUS */}
      <section className="grid min-w-0 grid-cols-1 gap-3 sm:grid-cols-2 xl:grid-cols-3">

        {statusItems.map((item, index) => {
          const Icon = item.icon;

          return (
            <Reveal key={item.title} delay={index * 0.06}>

              <motion.div
                whileHover={{ y: -3 }}
                className="group flex h-full min-w-0 items-center gap-3 rounded-2xl border border-white/[0.08] bg-[#351923]/85 p-3 transition-colors hover:border-[#B14A62]/40 sm:gap-4 sm:p-4"
              >

                <div className="shrink-0 rounded-xl bg-[#8B263D]/15 p-2.5 text-[#D8B7A0] transition-transform group-hover:scale-110 sm:p-3">
                  <Icon size={20} />
                </div>

                <div className="min-w-0">
                  <p className="text-[11px] text-[#B98A91] sm:text-xs">
                    {item.title}
                  </p>

                  <p className="mt-1 break-words text-xs font-semibold text-[#F4EBDD] sm:text-sm">
                    {item.description}
                  </p>
                </div>

              </motion.div>

            </Reveal>
          );
        })}

      </section>

      {/* WORKSPACE OVERVIEW */}
      <section className="min-w-0">

        <Reveal>

          <div className="mb-4 flex min-w-0 flex-col items-start justify-between gap-3 sm:mb-5 sm:flex-row sm:items-end">

            <div>
              <div className="mb-2 flex items-center gap-2">
                <span className="h-5 w-1 rounded-full bg-[#B14A62]" />

                <span className="text-[10px] font-semibold uppercase tracking-[0.2em] text-[#B14A62]">
                  Analytics
                </span>
              </div>

              <h2 className="text-lg font-bold tracking-tight text-[#F4EBDD] sm:text-xl">
                Workspace Overview
              </h2>

              <p className="mt-1 text-[11px] text-[#B98A91] sm:text-xs">
                Your development workspace at a glance.
              </p>
            </div>

            <span className="max-w-full rounded-lg border border-white/10 bg-[#351923]/70 px-3 py-2 text-[9px] text-[#B98A91] sm:text-[10px]">
              Awaiting backend integration
            </span>

          </div>

        </Reveal>

        {/* STATISTICS */}
        <div className="grid min-w-0 grid-cols-2 gap-3 sm:gap-4 xl:grid-cols-4">

          {stats.map((stat, index) => {
            const Icon = stat.icon;

            return (
              <Reveal key={stat.title} delay={index * 0.05}>

                <motion.div
                  whileHover={{ y: -3 }}
                  className="group relative h-full min-w-0 overflow-hidden rounded-xl border border-white/[0.08] bg-[#351923]/90 p-3 shadow-[0_10px_30px_rgba(0,0,0,0.15)] transition-all hover:border-[#B14A62]/40 sm:rounded-2xl sm:p-5"
                >

                  <div className="absolute -right-10 -top-10 h-28 w-28 rounded-full bg-[#8B263D]/10 blur-3xl transition group-hover:bg-[#8B263D]/20" />

                  <div className="relative flex min-w-0 items-start justify-between gap-2">

                    <span className="min-w-0 break-words pt-1 text-[11px] font-medium text-[#B98A91] sm:text-sm">
                      {stat.title}
                    </span>

                    <div className="shrink-0 rounded-lg border border-[#8B263D]/20 bg-[#8B263D]/15 p-2 text-[#D8B7A0] transition-transform group-hover:scale-110 sm:rounded-xl sm:p-3">
                      <Icon size={17} className="sm:h-5 sm:w-5" />
                    </div>

                  </div>

                  <div className="relative mt-4 flex items-end justify-between sm:mt-5">

                    <h3 className="text-2xl font-bold text-[#F4EBDD] sm:text-3xl">
                      {stat.value}
                    </h3>

                    <span className="mb-1 text-[9px] text-[#B98A91] sm:text-[10px]">
                      Total
                    </span>

                  </div>

                  <p className="relative mt-2 break-words text-[9px] leading-4 text-[#B98A91] sm:text-xs">
                    {stat.description}
                  </p>

                  <div className="mt-3 h-px bg-gradient-to-r from-[#8B263D]/50 to-transparent sm:mt-5" />

                </motion.div>

              </Reveal>
            );
          })}

        </div>
      </section>

      {/* REPOSITORIES AND ACTIVITY */}
      <section className="grid min-w-0 grid-cols-1 gap-4 xl:grid-cols-3">

        {/* RECENT REPOSITORIES */}
        <Reveal className="min-w-0 xl:col-span-2">

          <div className="h-full min-w-0 rounded-2xl border border-white/[0.08] bg-[#351923]/90 p-3 sm:p-5">

            <div className="flex min-w-0 items-center justify-between gap-2">

              <div className="min-w-0">
                <div className="mb-2 flex items-center gap-2">
                  <Code2 size={14} className="shrink-0 text-[#B14A62]" />

                  <span className="text-[10px] font-semibold uppercase tracking-widest text-[#B14A62]">
                    Codebases
                  </span>
                </div>

                <h2 className="text-sm font-bold text-[#F4EBDD] sm:text-base">
                  Recent Repositories
                </h2>

                <p className="mt-1 text-[10px] text-[#B98A91] sm:text-xs">
                  Your connected codebases
                </p>
              </div>

              <button
                type="button"
                className="flex shrink-0 items-center gap-1 rounded-lg border border-white/10 px-2 py-2 text-[10px] text-[#B98A91] transition hover:border-[#B14A62]/50 hover:text-[#D8B7A0] sm:gap-2 sm:px-3 sm:text-xs"
              >
                View all
                <ArrowRight size={13} />
              </button>

            </div>

            <div className="mt-4 flex min-h-[180px] flex-col items-center justify-center rounded-xl border border-dashed border-white/10 bg-[#160A0F]/40 px-3 py-6 text-center sm:mt-6 sm:min-h-[190px] sm:px-5">

              <div className="mb-3 rounded-2xl border border-[#8B263D]/30 bg-[#8B263D]/10 p-3 text-[#B14A62] sm:mb-4 sm:p-4">
                <FolderGit2 size={26} />
              </div>

              <h3 className="text-xs font-semibold text-[#F4EBDD] sm:text-sm">
                No repositories connected
              </h3>

              <p className="mt-2 max-w-sm text-[10px] leading-5 text-[#B98A91] sm:text-xs sm:leading-6">
                Connect your first repository to let RepoPilot AI analyze
                your codebase and investigate potential issues.
              </p>

              <div className="mt-3 flex items-center gap-2 text-[9px] text-[#B98A91] sm:mt-4 sm:text-[10px]">
                <GitBranch size={13} />
                Your repositories will appear here
              </div>

            </div>
          </div>

        </Reveal>

        {/* RECENT ACTIVITY */}
        <Reveal delay={0.1} className="min-w-0">

          <div className="h-full min-w-0 rounded-2xl border border-white/[0.08] bg-[#351923]/90 p-3 sm:p-5">

            <div className="mb-5">
              <div className="mb-2 flex items-center gap-2">
                <Clock3 size={14} className="text-[#D8B7A0]" />

                <span className="text-[10px] font-semibold uppercase tracking-widest text-[#D8B7A0]">
                  Timeline
                </span>
              </div>

              <h2 className="text-sm font-bold text-[#F4EBDD] sm:text-base">
                Recent Activity
              </h2>

              <p className="mt-1 text-[10px] text-[#B98A91] sm:text-xs">
                Latest workspace updates
              </p>
            </div>

            <div className="flex min-h-[180px] flex-col items-center justify-center px-2 py-5 text-center sm:min-h-[190px]">

              <div className="mb-3 rounded-2xl border border-[#D8B7A0]/20 bg-[#D8B7A0]/[0.07] p-3 text-[#D8B7A0] sm:mb-4 sm:p-4">
                <Bot size={26} />
              </div>

              <h3 className="text-xs font-semibold text-[#F4EBDD] sm:text-sm">
                Nothing happening yet
              </h3>

              <p className="mt-2 max-w-xs text-[10px] leading-5 text-[#B98A91] sm:text-xs sm:leading-6">
                Your investigations, code reviews, proposed fixes and
                test results will appear here.
              </p>

              <div className="mt-3 flex items-center gap-2 text-[9px] text-[#B98A91] sm:mt-4 sm:text-[10px]">
                <CheckCircle2 size={13} className="text-[#D8B7A0]" />
                Waiting for your first project
              </div>

            </div>

          </div>

        </Reveal>

      </section>

      {/* FOOTER */}
      <Reveal>

        <footer className="flex min-w-0 flex-col items-start justify-between gap-3 border-t border-white/[0.07] pt-4 sm:flex-row sm:items-center sm:pt-5">

          <p className="text-[9px] leading-5 text-[#B98A91] sm:text-[10px]">
            RepoPilot AI · Intelligent Software Engineering Workspace
          </p>

          <div className="flex items-center gap-2 text-[9px] text-[#B98A91] sm:text-[10px]">
            <span className="h-2 w-2 rounded-full bg-[#D8B7A0]" />
            Frontend ready for integration
          </div>

        </footer>

      </Reveal>

    </div>
  );
}

export default Dashboard;
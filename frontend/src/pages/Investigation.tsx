import { useState } from 'react';

import {
  Bot,
  BrainCircuit,
  GitBranch,
  Search,
  ShieldCheck,
  Sparkles,
  Terminal,
  Clock3,
  Activity,
  FileCode2,
  ArrowRight,
  Zap,
  CircleDot,
  ChevronDown,
  ChevronUp,
  AlertCircle,
  Lock,
} from 'lucide-react';

interface Agent {
  name: string;
  description: string;
  details: string;
  icon: typeof BrainCircuit;
}

const agents: Agent[] = [
  {
    name: 'Repository Analyst',
    description: 'Understands repository structure and dependencies.',
    details:
      'Examines project structure, identifies important files, and maps dependencies to establish repository context.',
    icon: BrainCircuit,
  },
  {
    name: 'Bug Detection Agent',
    description: 'Identifies potential bugs and code issues.',
    details:
      'Analyses code paths and identifies potential defects, suspicious patterns, and areas that require attention.',
    icon: Search,
  },
  {
    name: 'Code Fix Agent',
    description: 'Investigates possible solutions and patches.',
    details:
      'Evaluates possible fixes and prepares proposed code modifications for human review.',
    icon: FileCode2,
  },
  {
    name: 'Testing Agent',
    description: 'Validates proposed changes and test results.',
    details:
      'Checks proposed changes against available tests and reports validation results.',
    icon: ShieldCheck,
  },
];

const pipelineStages = [
  'Repository Analysis',
  'Issue Detection',
  'Root Cause Analysis',
  'Patch Generation',
  'Testing & Review',
];

function Investigation() {
  const [taskDescription, setTaskDescription] = useState('');
  const [selectedRepository, setSelectedRepository] = useState('');
  const [expandedAgent, setExpandedAgent] = useState<string | null>(null);
  const [validationError, setValidationError] = useState('');

  const handleDescriptionChange = (value: string) => {
    setTaskDescription(value);

    if (validationError) {
      setValidationError('');
    }
  };

  const handleStartInvestigation = () => {
    if (!selectedRepository) {
      setValidationError('Connect a repository before starting an investigation.');
      return;
    }

    if (!taskDescription.trim()) {
      setValidationError('Please describe the task you want to investigate.');
      return;
    }

    setValidationError(
      'Investigation API is not connected yet. Your task has not been submitted.'
    );
  };

  return (
    <div className="mx-auto w-full max-w-[1500px] space-y-7 text-[#F4EBDD]">

      {/* HEADER */}
      <section>
        <div className="mb-3 flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.2em] text-[#B98A91]">
          <span className="h-2 w-2 rounded-full bg-[#B14A62]" />
          Workspace / AI Investigation
        </div>

        <div className="flex flex-col justify-between gap-4 lg:flex-row lg:items-end">
          <div>
            <h1 className="text-3xl font-semibold tracking-tight sm:text-4xl">
              AI <span className="text-[#B14A62]">Investigation</span>
            </h1>

            <p className="mt-2 max-w-xl text-sm leading-6 text-[#B98A91]">
              Investigate code issues, understand repository behaviour,
              and prepare intelligent engineering solutions.
            </p>
          </div>

          <div className="flex items-center gap-2 rounded-xl border border-[#B14A62]/20 bg-[#351923]/60 px-4 py-3">
            <Activity size={17} className="text-[#D8B7A0]" />

            <span className="text-xs text-[#B98A91]">
              Investigation Engine
            </span>

            <span className="rounded-md bg-[#8B263D]/20 px-2 py-1 text-[10px] font-semibold text-[#D8B7A0]">
              API PENDING
            </span>
          </div>
        </div>
      </section>

      {/* OVERVIEW CARDS */}
      <section className="grid grid-cols-1 gap-4 sm:grid-cols-3">

        {[
          {
            label: 'Total Investigations',
            value: '—',
            description: 'Awaiting backend data',
            icon: Search,
          },
          {
            label: 'Active Agents',
            value: '—',
            description: 'Awaiting execution engine',
            icon: Bot,
          },
          {
            label: 'Completed Analyses',
            value: '—',
            description: 'Awaiting analysis results',
            icon: ShieldCheck,
          },
        ].map((item) => {
          const Icon = item.icon;

          return (
            <div
              key={item.label}
              className="glass-panel rounded-2xl p-5"
            >
              <div className="flex items-center justify-between">
                <span className="text-sm text-[#B98A91]">
                  {item.label}
                </span>

                <Icon size={19} className="text-[#D8B7A0]" />
              </div>

              <h2 className="mt-5 text-3xl font-semibold">
                {item.value}
              </h2>

              <p className="mt-2 text-xs text-[#B98A91]">
                {item.description}
              </p>
            </div>
          );
        })}

      </section>

      {/* MAIN WORKSPACE */}
      <section className="grid grid-cols-1 gap-5 xl:grid-cols-5">

        {/* TASK INPUT */}
        <div className="glass-panel rounded-2xl p-5 sm:p-6 xl:col-span-3">

          <div className="flex items-center gap-3">
            <div className="rounded-xl border border-[#B14A62]/20 bg-[#8B263D]/15 p-3">
              <Sparkles size={21} className="text-[#D8B7A0]" />
            </div>

            <div>
              <h2 className="font-semibold">
                Start New Investigation
              </h2>

              <p className="mt-1 text-xs text-[#B98A91]">
                Define the engineering task for AI analysis.
              </p>
            </div>
          </div>

          {/* REPOSITORY */}
          <div className="mt-7">
            <label
              htmlFor="repository"
              className="mb-2 block text-sm font-medium"
            >
              Select Repository
            </label>

            <div className="relative">
              <GitBranch
                size={17}
                className="absolute left-3 top-1/2 -translate-y-1/2 text-[#B98A91]"
              />

              <select
                id="repository"
                value={selectedRepository}
                onChange={(event) => {
                  setSelectedRepository(event.target.value);
                  setValidationError('');
                }}
                className="w-full appearance-none rounded-xl border border-[#B14A62]/20 bg-[#160A0F] px-10 py-3 text-sm text-[#B98A91] outline-none focus:border-[#B14A62]"
              >
                <option value="">
                  No repositories connected
                </option>
              </select>
            </div>

            <p className="mt-2 text-xs text-[#B98A91]">
              Connect a repository from the Repositories page first.
            </p>
          </div>

          {/* TASK DESCRIPTION */}
          <div className="mt-6">
            <div className="mb-2 flex items-center justify-between">
              <label
                htmlFor="task-description"
                className="text-sm font-medium"
              >
                Describe Your Task
              </label>

              <span className="text-xs text-[#B98A91]">
                {taskDescription.length}/2000
              </span>
            </div>

            <textarea
              id="task-description"
              value={taskDescription}
              onChange={(event) =>
                handleDescriptionChange(event.target.value)
              }
              rows={6}
              maxLength={2000}
              placeholder="Describe the bug, issue, or engineering task you want RepoPilot AI to investigate..."
              className="w-full resize-none rounded-xl border border-[#B14A62]/20 bg-[#160A0F]/70 p-4 text-sm leading-6 text-[#F4EBDD] outline-none placeholder:text-[#B98A91]/50 focus:border-[#B14A62]"
            />
          </div>

          {/* VALIDATION */}
          {validationError && (
            <div
              role="alert"
              className="mt-4 flex items-start gap-2 rounded-xl border border-[#8B263D]/50 bg-[#8B263D]/10 p-3 text-xs leading-5 text-[#D8B7A0]"
            >
              <AlertCircle size={16} className="mt-0.5 shrink-0" />
              {validationError}
            </div>
          )}

          {/* SUBMIT */}
          <button
            type="button"
            onClick={handleStartInvestigation}
            className="mt-5 flex w-full items-center justify-center gap-2 rounded-xl border border-[#B14A62]/30 bg-[#8B263D]/30 px-5 py-3.5 text-sm font-semibold text-[#F4EBDD] transition hover:bg-[#8B263D]/50"
          >
            <Zap size={17} />
            Check Investigation Readiness
            <ArrowRight size={17} />
          </button>

          <p className="mt-3 text-center text-xs text-[#B98A91]">
            Actual investigation execution requires backend integration.
          </p>

        </div>

        {/* AGENT PANEL */}
        <div className="glass-panel rounded-2xl p-5 sm:p-6 xl:col-span-2">

          <div className="flex items-center justify-between">
            <div>
              <h2 className="font-semibold">
                AI Agent Network
              </h2>

              <p className="mt-1 text-xs text-[#B98A91]">
                Investigation architecture
              </p>
            </div>

            <div className="rounded-xl bg-[#8B263D]/15 p-3">
              <BrainCircuit size={21} className="text-[#D8B7A0]" />
            </div>
          </div>

          <div className="mt-7 space-y-4">
            {agents.map((agent) => {
              const Icon = agent.icon;
              const isExpanded = expandedAgent === agent.name;

              return (
                <div
                  key={agent.name}
                  className="rounded-xl border border-[#B14A62]/15 bg-[#160A0F]/50"
                >
                  <button
                    type="button"
                    onClick={() =>
                      setExpandedAgent(
                        isExpanded ? null : agent.name
                      )
                    }
                    aria-expanded={isExpanded}
                    className="flex w-full items-start gap-3 p-4 text-left"
                  >
                    <div className="rounded-lg bg-[#8B263D]/20 p-2.5">
                      <Icon
                        size={19}
                        className="text-[#D8B7A0]"
                      />
                    </div>

                    <div className="min-w-0 flex-1">
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <h3 className="text-sm font-medium">
                          {agent.name}
                        </h3>

                        <span className="flex items-center gap-1.5 text-[10px] text-[#B98A91]">
                          <CircleDot size={11} />
                          NOT STARTED
                        </span>
                      </div>

                      <p className="mt-1 text-xs leading-5 text-[#B98A91]">
                        {agent.description}
                      </p>
                    </div>

                    {isExpanded ? (
                      <ChevronUp
                        size={16}
                        className="mt-1 text-[#B98A91]"
                      />
                    ) : (
                      <ChevronDown
                        size={16}
                        className="mt-1 text-[#B98A91]"
                      />
                    )}
                  </button>

                  {isExpanded && (
                    <div className="border-t border-[#B14A62]/15 px-4 py-3">
                      <p className="text-xs leading-6 text-[#B98A91]">
                        {agent.details}
                      </p>
                    </div>
                  )}
                </div>
              );
            })}
          </div>

        </div>

      </section>

      {/* PIPELINE */}
      <section className="glass-panel rounded-2xl p-5 sm:p-6">

        <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
          <div>
            <h2 className="font-semibold">
              Investigation Pipeline
            </h2>

            <p className="mt-1 text-xs text-[#B98A91]">
              Stages followed during an investigation.
            </p>
          </div>

          <span className="w-fit rounded-lg border border-[#B14A62]/20 bg-[#8B263D]/10 px-3 py-2 text-[10px] font-semibold tracking-wider text-[#D8B7A0]">
            5 STAGES
          </span>
        </div>

        <div className="mt-7 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-5">

          {pipelineStages.map((stage, index) => (
            <div
              key={stage}
              className="rounded-xl border border-[#B14A62]/15 bg-[#160A0F]/50 p-4"
            >
              <div className="mb-4 flex items-center justify-between">
                <span className="text-xs font-semibold text-[#D8B7A0]">
                  STEP 0{index + 1}
                </span>

                <Clock3
                  size={15}
                  className="text-[#B98A91]"
                />
              </div>

              <p className="text-sm font-medium">
                {stage}
              </p>

              <p className="mt-2 text-[11px] text-[#B98A91]">
                Awaiting execution
              </p>
            </div>
          ))}

        </div>

      </section>

      {/* CONSOLE */}
      <section className="overflow-hidden rounded-2xl border border-[#B14A62]/20 bg-[#160A0F]/90">

        <div className="flex items-center justify-between border-b border-[#B14A62]/15 px-5 py-4">
          <div className="flex items-center gap-2">
            <Terminal size={17} className="text-[#D8B7A0]" />

            <h2 className="text-sm font-semibold">
              Investigation Console
            </h2>
          </div>

          <span className="text-[10px] font-semibold tracking-wider text-[#B98A91]">
            SYSTEM STATUS
          </span>
        </div>

        <div className="space-y-3 p-5 font-mono text-xs">

          <p className="text-[#B98A91]">
            <span className="text-[#D8B7A0]">[SYSTEM]</span>
            {' '}Investigation workspace initialized.
          </p>

          <p className="text-[#B98A91]">
            <span className="text-[#D8B7A0]">[AGENTS]</span>
            {' '}Agent architecture loaded.
          </p>

          <p className="text-[#B98A91]">
            <span className="text-[#D8B7A0]">[REPOSITORY]</span>
            {' '}Waiting for repository connection.
          </p>

          <p className="text-[#B98A91]">
            <span className="text-[#D8B7A0]">[API]</span>
            {' '}Investigation endpoint not configured.
          </p>

          <p className="flex items-center gap-2 text-[#D8B7A0]">
            <Lock size={13} />
            Execution disabled until backend integration.
          </p>

        </div>

      </section>

    </div>
  );
}

export default Investigation;
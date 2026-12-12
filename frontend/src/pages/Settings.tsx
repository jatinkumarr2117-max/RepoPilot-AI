import { useEffect, useState } from 'react';

import {
  Settings as SettingsIcon,
  User,
  Palette,
  Bot,
  FolderGit2,
  Bell,
  ShieldCheck,
  Save,
  RotateCcw,
  Check,
  Sparkles,
  Lock,
  GitBranch,
  Monitor,
  Moon,
  Sun,
  ChevronRight,
  AlertCircle,
} from 'lucide-react';

type SettingsSection =
  | 'General'
  | 'Appearance'
  | 'AI Configuration'
  | 'Repositories'
  | 'Notifications'
  | 'Security';

type Theme = 'Dark' | 'Light' | 'System';

interface SavedPreferences {
  workspaceName: string;
  username: string;
  theme: Theme;
  animations: boolean;
  autoAnalysis: boolean;
  humanApproval: boolean;
  notifications: {
    investigations: boolean;
    bugs: boolean;
    patches: boolean;
    tests: boolean;
  };
}

const DEFAULT_PREFERENCES: SavedPreferences = {
  workspaceName: 'RepoPilot Workspace',
  username: 'Developer',
  theme: 'Dark',
  animations: true,
  autoAnalysis: false,
  humanApproval: true,
  notifications: {
    investigations: true,
    bugs: true,
    patches: true,
    tests: false,
  },
};

const SETTINGS_STORAGE_KEY = 'repopilot-settings';

function loadSavedPreferences(): SavedPreferences {
  try {
    const stored = localStorage.getItem(SETTINGS_STORAGE_KEY);

    if (!stored) return DEFAULT_PREFERENCES;

    const preferences = JSON.parse(stored) as Partial<SavedPreferences>;

    const validTheme: Theme =
      preferences.theme === 'Light' ||
      preferences.theme === 'System' ||
      preferences.theme === 'Dark'
        ? preferences.theme
        : 'Dark';

    return {
      ...DEFAULT_PREFERENCES,
      ...preferences,
      theme: validTheme,
      notifications: {
        ...DEFAULT_PREFERENCES.notifications,
        ...(preferences.notifications ?? {}),
      },
    };
  } catch {
    return DEFAULT_PREFERENCES;
  }
}

function SettingsPage() {
  const [initialPreferences] = useState<SavedPreferences>(
    loadSavedPreferences
  );

  const [activeSection, setActiveSection] =
    useState<SettingsSection>('General');

  const [workspaceName, setWorkspaceName] =
    useState(initialPreferences.workspaceName);

  const [username, setUsername] =
    useState(initialPreferences.username);

  const [theme, setTheme] =
    useState<Theme>(initialPreferences.theme);

  const [animations, setAnimations] =
    useState(initialPreferences.animations);

  const [autoAnalysis, setAutoAnalysis] =
    useState(initialPreferences.autoAnalysis);

  const [humanApproval, setHumanApproval] =
    useState(initialPreferences.humanApproval);

  const [notifications, setNotifications] = useState(
    initialPreferences.notifications
  );

  const [saved, setSaved] = useState(false);
  const [saveError, setSaveError] = useState('');

  // Apply theme globally whenever the selection changes.
  useEffect(() => {
    document.documentElement.setAttribute(
      'data-theme',
      theme.toLowerCase()
    );
  }, [theme]);

  const sections = [
    { name: 'General' as const, icon: User },
    { name: 'Appearance' as const, icon: Palette },
    { name: 'AI Configuration' as const, icon: Bot },
    { name: 'Repositories' as const, icon: FolderGit2 },
    { name: 'Notifications' as const, icon: Bell },
    { name: 'Security' as const, icon: ShieldCheck },
  ];

  const markChanged = () => {
    setSaved(false);
    setSaveError('');
  };

  const toggleNotification = (
    key: keyof typeof notifications
  ) => {
    setNotifications((previous) => ({
      ...previous,
      [key]: !previous[key],
    }));
    markChanged();
  };

  const renderToggle = (
    value: boolean,
    onChange: () => void,
    label: string
  ) => (
    <button
      type="button"
      role="switch"
      aria-label={label}
      aria-checked={value}
      onClick={onChange}
      className={`relative h-6 w-11 shrink-0 rounded-full transition-colors ${
        value ? 'bg-[#8B263D]' : 'bg-[#5B1728]'
      }`}
    >
      <span
        className={`absolute top-1 h-4 w-4 rounded-full bg-[#F4EBDD] transition-all ${
          value ? 'left-6' : 'left-1'
        }`}
      />
    </button>
  );

  const renderInput = (
    value: string,
    onChange: (value: string) => void,
    label: string
  ) => (
    <input
      type="text"
      value={value}
      aria-label={label}
      onChange={(event) => {
        onChange(event.target.value);
        markChanged();
      }}
      className="mt-2 h-11 w-full rounded-xl border border-[#B14A62]/20 bg-[#160A0F]/70 px-4 text-sm text-[#F4EBDD] outline-none transition focus:border-[#B14A62]/70"
    />
  );

  const renderSettingRow = (
    title: string,
    description: string,
    value: boolean,
    onChange: () => void
  ) => (
    <div className="flex items-center justify-between gap-4 border-b border-[#B14A62]/10 py-5 last:border-0">
      <div className="min-w-0">
        <h3 className="text-sm font-medium text-[#F4EBDD]">
          {title}
        </h3>
        <p className="mt-1 text-xs leading-5 text-[#B98A91]">
          {description}
        </p>
      </div>

      {renderToggle(value, onChange, title)}
    </div>
  );

  const handleSave = () => {
    if (!workspaceName.trim() || !username.trim()) {
      setSaveError(
        'Workspace name and developer name cannot be empty.'
      );
      setSaved(false);
      return;
    }

    const preferences: SavedPreferences = {
      workspaceName: workspaceName.trim(),
      username: username.trim(),
      theme,
      animations,
      autoAnalysis,
      humanApproval,
      notifications,
    };

    try {
      localStorage.setItem(
        SETTINGS_STORAGE_KEY,
        JSON.stringify(preferences)
      );

      setWorkspaceName(preferences.workspaceName);
      setUsername(preferences.username);
      setSaveError('');
      setSaved(true);

      window.setTimeout(() => setSaved(false), 2500);
    } catch {
      setSaved(false);
      setSaveError(
        'Unable to save preferences in this browser.'
      );
    }
  };

  const handleReset = () => {
    setWorkspaceName(DEFAULT_PREFERENCES.workspaceName);
    setUsername(DEFAULT_PREFERENCES.username);
    setTheme(DEFAULT_PREFERENCES.theme);
    setAnimations(DEFAULT_PREFERENCES.animations);
    setAutoAnalysis(DEFAULT_PREFERENCES.autoAnalysis);
    setHumanApproval(DEFAULT_PREFERENCES.humanApproval);
    setNotifications({ ...DEFAULT_PREFERENCES.notifications });

    try {
      localStorage.removeItem(SETTINGS_STORAGE_KEY);
      setSaveError('');
      setSaved(false);
    } catch {
      setSaveError('Unable to reset saved preferences.');
    }
  };

  const renderContent = () => {
    switch (activeSection) {
      case 'General':
        return (
          <>
            <SectionHeading
              title="General Preferences"
              description="Manage your workspace identity and basic preferences."
            />

            <div className="grid gap-6 sm:grid-cols-2">
              <div>
                <label className="text-xs font-medium text-[#B98A91]">
                  Workspace Name
                </label>
                {renderInput(
                  workspaceName,
                  setWorkspaceName,
                  'Workspace Name'
                )}
              </div>

              <div>
                <label className="text-xs font-medium text-[#B98A91]">
                  Developer Name
                </label>
                {renderInput(username, setUsername, 'Developer Name')}
              </div>
            </div>

            <div className="mt-7 rounded-xl border border-[#B14A62]/15 bg-[#8B263D]/10 p-4">
              <div className="flex items-center gap-3">
                <GitBranch className="text-[#D8B7A0]" size={20} />
                <div>
                  <h3 className="text-sm font-semibold">
                    RepoPilot AI Workspace
                  </h3>
                  <p className="mt-1 text-xs text-[#B98A91]">
                    Your centralized software engineering environment.
                  </p>
                </div>
              </div>
            </div>
          </>
        );

      case 'Appearance':
        return (
          <>
            <SectionHeading
              title="Appearance"
              description="Customize the visual experience of RepoPilot AI."
            />

            <h3 className="mb-3 text-sm font-medium">
              Interface Theme
            </h3>

            <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
              {[
                { name: 'Dark' as const, icon: Moon },
                { name: 'Light' as const, icon: Sun },
                { name: 'System' as const, icon: Monitor },
              ].map((item) => {
                const Icon = item.icon;
                const selected = theme === item.name;

                return (
                  <button
                    key={item.name}
                    type="button"
                    aria-pressed={selected}
                    onClick={() => {
                      setTheme(item.name);
                      markChanged();
                    }}
                    className={`flex items-center gap-3 rounded-xl border p-4 text-sm transition ${
                      selected
                        ? 'border-[#B14A62]/60 bg-[#8B263D]/15 text-[#D8B7A0]'
                        : 'border-[#B14A62]/15 bg-[#160A0F]/40 text-[#B98A91] hover:border-[#B14A62]/40'
                    }`}
                  >
                    <Icon size={19} />
                    {item.name}
                    {selected && (
                      <Check size={16} className="ml-auto" />
                    )}
                  </button>
                );
              })}
            </div>

            <div className="mt-6">
              {renderSettingRow(
                'Interface Animations',
                'Enable subtle animations and interface transitions.',
                animations,
                () => {
                  setAnimations((previous) => !previous);
                  markChanged();
                }
              )}
            </div>

            <p className="mt-3 text-xs text-[#B98A91]">
              Theme changes apply immediately. Save Preferences
              to keep your selection after refreshing.
            </p>
          </>
        );

      case 'AI Configuration':
        return (
          <>
            <SectionHeading
              title="AI Configuration"
              description="Configure AI investigation and code review preferences."
            />

            <div className="mb-6 rounded-xl border border-[#B14A62]/20 bg-[#8B263D]/10 p-4">
              <div className="flex items-center gap-3">
                <Sparkles size={22} className="text-[#D8B7A0]" />
                <div>
                  <h3 className="text-sm font-semibold">
                    AI Agent Orchestration
                  </h3>
                  <p className="mt-1 text-xs text-[#B98A91]">
                    Agent configuration will connect to the AI/ML
                    orchestration service.
                  </p>
                </div>
              </div>
            </div>

            {renderSettingRow(
              'Automatic Analysis',
              'Save your preference for automatic repository analysis.',
              autoAnalysis,
              () => {
                setAutoAnalysis((previous) => !previous);
                markChanged();
              }
            )}

            {renderSettingRow(
              'Human Approval Required',
              'Require developer approval before applying proposed patches.',
              humanApproval,
              () => {
                setHumanApproval((previous) => !previous);
                markChanged();
              }
            )}

            <div className="mt-5 rounded-xl border border-[#B14A62]/15 bg-[#160A0F]/50 p-4">
              <div className="flex items-center gap-2">
                <Lock size={16} className="text-[#D8B7A0]" />
                <span className="text-xs font-semibold">
                  Human-in-the-loop protection
                </span>
              </div>
              <p className="mt-2 text-xs leading-5 text-[#B98A91]">
                AI-generated patches should always be reviewed and
                approved before being applied to a repository.
              </p>
            </div>
          </>
        );

      case 'Repositories':
        return (
          <>
            <SectionHeading
              title="Repository Preferences"
              description="Manage repository connection and analysis preferences."
            />

            <div className="rounded-xl border border-[#B14A62]/15 bg-[#160A0F]/50 p-5">
              <div className="flex items-center gap-3">
                <GitBranch size={22} className="text-[#D8B7A0]" />
                <div>
                  <h3 className="text-sm font-semibold">
                    Repository Integration
                  </h3>
                  <p className="mt-1 text-xs text-[#B98A91]">
                    Git provider connection is not configured yet.
                  </p>
                </div>
              </div>

              <span className="mt-5 inline-flex rounded-full border border-[#B14A62]/20 bg-[#8B263D]/10 px-3 py-1 text-[10px] font-semibold text-[#D8B7A0]">
                Integration Pending
              </span>
            </div>

            <div className="mt-6">
              {renderSettingRow(
                'Automatic Repository Analysis',
                'Save your analysis preference for future repository integration.',
                autoAnalysis,
                () => {
                  setAutoAnalysis((previous) => !previous);
                  markChanged();
                }
              )}
            </div>
          </>
        );

      case 'Notifications':
        return (
          <>
            <SectionHeading
              title="Notifications"
              description="Choose which RepoPilot AI activities you want to receive alerts for."
            />

            {renderSettingRow(
              'Investigation Updates',
              'Receive updates when an investigation is completed.',
              notifications.investigations,
              () => toggleNotification('investigations')
            )}

            {renderSettingRow(
              'Bug Detection Alerts',
              'Receive alerts when bugs are detected.',
              notifications.bugs,
              () => toggleNotification('bugs')
            )}

            {renderSettingRow(
              'Code Patch Updates',
              'Receive notifications when patches are proposed.',
              notifications.patches,
              () => toggleNotification('patches')
            )}

            {renderSettingRow(
              'Test Execution Updates',
              'Receive updates about test execution results.',
              notifications.tests,
              () => toggleNotification('tests')
            )}

            <p className="mt-4 text-xs text-[#B98A91]">
              Preferences are stored locally. Actual notification delivery
              requires backend integration.
            </p>
          </>
        );

      case 'Security':
        return (
          <>
            <SectionHeading
              title="Security & Access"
              description="Review important security principles for your workspace."
            />

            <div className="space-y-4">
              {[
                {
                  title: 'Human Approval',
                  description:
                    'Developer approval is required before applying AI-generated patches.',
                },
                {
                  title: 'Isolated Code Execution',
                  description:
                    'Repository code should execute only in restricted isolated environments.',
                },
                {
                  title: 'Credential Protection',
                  description:
                    'Repository credentials and access tokens must be handled securely.',
                },
              ].map((item) => (
                <div
                  key={item.title}
                  className="flex gap-3 rounded-xl border border-[#B14A62]/15 bg-[#160A0F]/50 p-4"
                >
                  <ShieldCheck
                    size={20}
                    className="mt-0.5 shrink-0 text-[#D8B7A0]"
                  />
                  <div>
                    <h3 className="text-sm font-semibold">
                      {item.title}
                    </h3>
                    <p className="mt-1 text-xs leading-5 text-[#B98A91]">
                      {item.description}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </>
        );
    }
  };

  return (
    <div className="mx-auto w-full max-w-[1500px] space-y-6 text-[#F4EBDD]">
      <section>
        <div className="mb-2 flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.2em] text-[#B14A62]">
          <SettingsIcon size={15} />
          Workspace Control
        </div>

        <h1 className="text-2xl font-bold tracking-tight sm:text-3xl">
          Settings
        </h1>

        <p className="mt-2 text-sm text-[#B98A91]">
          Configure your RepoPilot AI workspace and preferences.
        </p>
      </section>

      <section className="grid grid-cols-1 items-start gap-5 lg:grid-cols-[250px_minmax(0,1fr)]">
        <aside className="glass-panel rounded-2xl p-3">
          <p className="px-3 py-3 text-[10px] font-semibold uppercase tracking-[0.18em] text-[#B98A91]/70">
            Preferences
          </p>

          <nav className="space-y-1" aria-label="Settings sections">
            {sections.map((section) => {
              const Icon = section.icon;
              const selected = activeSection === section.name;

              return (
                <button
                  key={section.name}
                  type="button"
                  aria-current={selected ? 'page' : undefined}
                  onClick={() => setActiveSection(section.name)}
                  className={`flex w-full items-center gap-3 rounded-xl border px-3 py-3 text-left text-sm transition-all ${
                    selected
                      ? 'border-[#B14A62]/25 bg-[#8B263D]/20 font-semibold text-[#D8B7A0]'
                      : 'border-transparent text-[#B98A91] hover:bg-white/[0.04] hover:text-[#F4EBDD]'
                  }`}
                >
                  <Icon size={17} />
                  <span className="flex-1">{section.name}</span>
                  {selected && <ChevronRight size={15} />}
                </button>
              );
            })}
          </nav>
        </aside>

        <div className="glass-panel min-w-0 rounded-2xl p-5 sm:p-7">
          <div className="mb-6 flex items-center justify-between border-b border-[#B14A62]/15 pb-5">
            <div>
              <h2 className="text-lg font-semibold">
                {activeSection}
              </h2>
              <p className="mt-1 text-xs text-[#B98A91]">
                Workspace configuration
              </p>
            </div>

            <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-[#B14A62]/20 bg-[#8B263D]/15 text-[#D8B7A0]">
              <SettingsIcon size={19} />
            </div>
          </div>

          {renderContent()}

          {saveError && (
            <div
              role="alert"
              className="mt-6 flex items-center gap-2 rounded-xl border border-[#B14A62]/30 bg-[#8B263D]/10 p-3 text-xs text-[#F4EBDD]"
            >
              <AlertCircle
                size={16}
                className="shrink-0 text-[#D8B7A0]"
              />
              {saveError}
            </div>
          )}

          <div className="mt-8 flex flex-wrap items-center justify-between gap-3 border-t border-[#B14A62]/15 pt-5">
            <button
              type="button"
              onClick={handleReset}
              className="flex items-center gap-2 rounded-xl border border-[#B14A62]/20 px-4 py-2.5 text-xs font-medium text-[#B98A91] transition hover:bg-[#8B263D]/10 hover:text-[#F4EBDD]"
            >
              <RotateCcw size={15} />
              Reset
            </button>

            <button
              type="button"
              onClick={handleSave}
              className="flex items-center gap-2 rounded-xl bg-[#8B263D] px-5 py-2.5 text-xs font-semibold text-[#F4EBDD] shadow-[0_0_20px_rgba(139,38,61,0.20)] transition hover:bg-[#B14A62]"
            >
              {saved ? <Check size={16} /> : <Save size={16} />}
              {saved ? 'Saved Locally' : 'Save Preferences'}
            </button>
          </div>

          <p className="mt-4 text-center text-[10px] text-[#B98A91]/60">
            Preferences are currently stored in this browser. Server
            synchronization is pending.
          </p>
        </div>
      </section>

      <div className="flex items-center justify-center gap-2 border-t border-[#B14A62]/10 py-5 text-[10px] tracking-wider text-[#B98A91]/50">
        <GitBranch size={12} />
        REPOPILOT AI · WORKSPACE SETTINGS
      </div>
    </div>
  );
}

function SectionHeading({
  title,
  description,
}: {
  title: string;
  description: string;
}) {
  return (
    <div className="mb-6">
      <h3 className="text-base font-semibold text-[#F4EBDD]">
        {title}
      </h3>
      <p className="mt-2 text-xs leading-5 text-[#B98A91]">
        {description}
      </p>
    </div>
  );
}

export default SettingsPage;
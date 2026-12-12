import { useState, type FormEvent } from 'react';
import { Link } from 'react-router-dom';
import {
  LockKeyhole,
  Eye,
  EyeOff,
  ArrowLeft,
  ShieldCheck,
  KeyRound,
} from 'lucide-react';

export default function ResetPassword() {
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');

  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);

  const [error, setError] = useState('');

  const handleSubmit = (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setError('');

    if (password.length < 8) {
      setError('Password must contain at least 8 characters.');
      return;
    }

    if (password !== confirmPassword) {
      setError('Passwords do not match.');
      return;
    }

    setError(
      'Password reset API is not connected yet. Backend integration is required.'
    );
  };

  return (
    <main className="app-background relative flex min-h-screen items-center justify-center overflow-hidden px-4 py-10 text-[#F4EBDD]">

      <div className="pointer-events-none absolute -left-40 top-0 h-96 w-96 rounded-full bg-[#8B263D]/15 blur-[120px]" />

      <div className="pointer-events-none absolute -bottom-40 -right-20 h-96 w-96 rounded-full bg-[#B14A62]/10 blur-[120px]" />

      <div className="relative z-10 w-full max-w-md">

        {/* Logo */}
        <Link
          to="/login"
          className="mb-8 flex items-center justify-center gap-3"
        >
          <div className="flex h-11 w-11 items-center justify-center rounded-xl border border-[#B14A62]/40 bg-[#5B1728]/40">
            <KeyRound size={22} className="text-[#D8B7A0]" />
          </div>

          <span className="text-2xl font-bold tracking-tight">
            Repo<span className="text-[#B14A62]">Pilot</span>
            <span className="ml-1 text-sm font-medium text-[#B98A91]">
              AI
            </span>
          </span>
        </Link>

        {/* Reset Password Card */}
        <div className="glass-panel rounded-2xl border border-[#8B263D]/30 p-7 shadow-2xl shadow-black/30 sm:p-9">

          <div className="mb-6 flex h-14 w-14 items-center justify-center rounded-2xl border border-[#B14A62]/30 bg-[#5B1728]/30">
            <LockKeyhole size={26} className="text-[#D8B7A0]" />
          </div>

          <div className="mb-7">
            <p className="mb-2 text-xs font-semibold uppercase tracking-[0.2em] text-[#B14A62]">
              Account Security
            </p>

            <h1 className="text-3xl font-bold tracking-tight">
              Reset Password
            </h1>

            <p className="mt-3 text-sm leading-6 text-[#B98A91]">
              Create a new password for your RepoPilot AI account.
              Choose a strong password that you haven't used before.
            </p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-5">

            {/* New Password */}
            <div>
              <label className="mb-2 block text-sm font-medium">
                New Password
              </label>

              <div className="relative">
                <input
                  type={showPassword ? 'text' : 'password'}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Enter new password"
                  required
                  minLength={8}
                  className="w-full rounded-xl border border-[#8B263D]/30 bg-[#160A0F]/70 px-4 py-3 pr-12 text-sm text-[#F4EBDD] outline-none transition placeholder:text-[#B98A91]/50 focus:border-[#B14A62] focus:ring-2 focus:ring-[#8B263D]/20"
                />

                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-4 top-1/2 -translate-y-1/2 text-[#B98A91] hover:text-[#F4EBDD]"
                >
                  {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                </button>
              </div>

              <p className="mt-2 text-xs text-[#B98A91]">
                Use at least 8 characters.
              </p>
            </div>

            {/* Confirm Password */}
            <div>
              <label className="mb-2 block text-sm font-medium">
                Confirm New Password
              </label>

              <div className="relative">
                <input
                  type={showConfirmPassword ? 'text' : 'password'}
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                  placeholder="Confirm new password"
                  required
                  className="w-full rounded-xl border border-[#8B263D]/30 bg-[#160A0F]/70 px-4 py-3 pr-12 text-sm text-[#F4EBDD] outline-none transition placeholder:text-[#B98A91]/50 focus:border-[#B14A62] focus:ring-2 focus:ring-[#8B263D]/20"
                />

                <button
                  type="button"
                  onClick={() =>
                    setShowConfirmPassword(!showConfirmPassword)
                  }
                  className="absolute right-4 top-1/2 -translate-y-1/2 text-[#B98A91] hover:text-[#F4EBDD]"
                >
                  {showConfirmPassword ? (
                    <EyeOff size={18} />
                  ) : (
                    <Eye size={18} />
                  )}
                </button>
              </div>
            </div>

            {/* Error Message */}
            {error && (
              <div className="rounded-xl border border-[#B14A62]/30 bg-[#5B1728]/20 px-4 py-3 text-sm leading-5 text-[#E6A5B0]">
                {error}
              </div>
            )}

            {/* Submit */}
            <button
              type="submit"
              className="flex w-full items-center justify-center gap-2 rounded-xl bg-[#8B263D] px-5 py-3.5 text-sm font-semibold text-white shadow-lg shadow-[#5B1728]/20 transition hover:bg-[#A3334D] active:scale-[0.99]"
            >
              <ShieldCheck size={18} />
              Update Password
            </button>

          </form>

          {/* Back to Login */}
          <div className="mt-7 border-t border-[#8B263D]/20 pt-6">
            <Link
              to="/login"
              className="flex items-center justify-center gap-2 text-sm text-[#B98A91] transition hover:text-[#F4EBDD]"
            >
              <ArrowLeft size={16} />
              Back to Sign In
            </Link>
          </div>

        </div>

        <p className="mt-6 text-center text-xs text-[#B98A91]/60">
          RepoPilot AI · Secure Developer Workspace
        </p>

      </div>
    </main>
  );
}
import { useState, type FormEvent } from 'react';
import { Link } from 'react-router-dom';
import {
  MailCheck,
  ShieldCheck,
  ArrowLeft,
  RefreshCw,
  KeyRound,
} from 'lucide-react';

export default function VerifyEmail() {
  const [code, setCode] = useState(['', '', '', '', '', '']);
  const [error, setError] = useState('');
  const [resendMessage, setResendMessage] = useState('');

  const handleCodeChange = (value: string, index: number) => {
    if (!/^\d?$/.test(value)) return;

    const updatedCode = [...code];
    updatedCode[index] = value;
    setCode(updatedCode);

    setError('');

    if (value && index < 5) {
      document.getElementById(`verification-${index + 1}`)?.focus();
    }
  };

  const handleKeyDown = (
    e: React.KeyboardEvent<HTMLInputElement>,
    index: number
  ) => {
    if (e.key === 'Backspace' && !code[index] && index > 0) {
      document.getElementById(`verification-${index - 1}`)?.focus();
    }
  };

  const handleSubmit = (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();

    const verificationCode = code.join('');

    if (verificationCode.length !== 6) {
      setError('Please enter the complete 6-digit verification code.');
      return;
    }

    setError(
      'Email verification API is not connected yet. Backend integration is required.'
    );
  };

  const handleResend = () => {
    setResendMessage(
      'Resend service is not connected yet. Backend integration is required.'
    );
  };

  return (
    <main className="app-background relative flex min-h-screen items-center justify-center overflow-hidden px-4 py-10 text-[#F4EBDD]">

      {/* Background effects */}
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

        {/* Verification Card */}
        <div className="glass-panel rounded-2xl border border-[#8B263D]/30 p-7 shadow-2xl shadow-black/30 sm:p-9">

          <div className="mb-6 flex h-14 w-14 items-center justify-center rounded-2xl border border-[#B14A62]/30 bg-[#5B1728]/30">
            <MailCheck size={27} className="text-[#D8B7A0]" />
          </div>

          <p className="mb-2 text-xs font-semibold uppercase tracking-[0.2em] text-[#B14A62]">
            Account Verification
          </p>

          <h1 className="text-3xl font-bold tracking-tight">
            Verify Your Email
          </h1>

          <p className="mt-3 text-sm leading-6 text-[#B98A91]">
            Enter the 6-digit verification code sent to your registered
            email address to verify your RepoPilot AI account.
          </p>

          {/* Verification Form */}
          <form onSubmit={handleSubmit} className="mt-8 space-y-6">

            <div>
              <label className="mb-4 block text-sm font-medium">
                Verification Code
              </label>

              <div className="flex justify-between gap-2">
                {code.map((digit, index) => (
                  <input
                    key={index}
                    id={`verification-${index}`}
                    type="text"
                    inputMode="numeric"
                    autoComplete="one-time-code"
                    maxLength={1}
                    value={digit}
                    onChange={(e) =>
                      handleCodeChange(e.target.value, index)
                    }
                    onKeyDown={(e) => handleKeyDown(e, index)}
                    className="h-12 w-12 rounded-xl border border-[#8B263D]/40 bg-[#160A0F]/70 text-center text-xl font-bold text-[#F4EBDD] outline-none transition focus:border-[#B14A62] focus:ring-2 focus:ring-[#8B263D]/20 sm:h-14 sm:w-14"
                    aria-label={`Verification digit ${index + 1}`}
                  />
                ))}
              </div>
            </div>

            {/* Error */}
            {error && (
              <div className="rounded-xl border border-[#B14A62]/30 bg-[#5B1728]/20 px-4 py-3 text-sm text-[#E6A5B0]">
                {error}
              </div>
            )}

            {/* Verify Button */}
            <button
              type="submit"
              className="flex w-full items-center justify-center gap-2 rounded-xl bg-[#8B263D] px-5 py-3.5 text-sm font-semibold text-white shadow-lg shadow-[#5B1728]/20 transition hover:bg-[#A3334D] active:scale-[0.99]"
            >
              <ShieldCheck size={18} />
              Verify Email
            </button>
          </form>

          {/* Resend Code */}
          <div className="mt-6 text-center">
            <p className="text-sm text-[#B98A91]">
              Didn't receive the code?
            </p>

            <button
              type="button"
              onClick={handleResend}
              className="mt-2 inline-flex items-center gap-2 text-sm font-semibold text-[#D8B7A0] transition hover:text-[#F4EBDD]"
            >
              <RefreshCw size={15} />
              Resend Verification Code
            </button>

            {resendMessage && (
              <p className="mt-3 text-xs leading-5 text-[#E6A5B0]">
                {resendMessage}
              </p>
            )}
          </div>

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
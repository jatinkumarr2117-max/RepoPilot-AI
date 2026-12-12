import { useState, type FormEvent } from 'react';
import { Link } from 'react-router-dom';
import {
  GitBranch,
  Mail,
  ArrowLeft,
  ArrowRight,
  ShieldCheck,
  CheckCircle2,
  AlertCircle,
} from 'lucide-react';

function ForgotPassword() {
  const [email, setEmail] = useState('');
  const [loading, setLoading] = useState(false);
  const [submitted, setSubmitted] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setError('');
    setSubmitted(false);
    setLoading(true);

    // Password reset API will be connected here.
    setTimeout(() => {
      setLoading(false);
      setError(
        'Password reset service is not connected yet. Please try again after backend integration.'
      );
    }, 700);
  };

  return (
    <div className="relative flex min-h-screen items-center justify-center overflow-hidden bg-[#160A0F] p-5 text-[#F4EBDD]">

      {/* Background */}
      <div className="pointer-events-none absolute inset-0">
        <div className="absolute -right-40 -top-40 h-96 w-96 rounded-full bg-[#8B263D]/15 blur-[120px]" />
        <div className="absolute -bottom-40 -left-40 h-96 w-96 rounded-full bg-[#5B1728]/20 blur-[120px]" />

        <div
          className="absolute inset-0 opacity-[0.04]"
          style={{
            backgroundImage:
              'linear-gradient(#B98A91 1px, transparent 1px), linear-gradient(90deg, #B98A91 1px, transparent 1px)',
            backgroundSize: '45px 45px',
          }}
        />
      </div>

      <div className="relative z-10 w-full max-w-md">

        {/* Logo */}
        <div className="mb-9 flex items-center justify-center gap-3">
          <div className="flex h-12 w-12 items-center justify-center rounded-xl border border-[#B14A62]/40 bg-[#5B1728]">
            <GitBranch size={25} />
          </div>

          <div>
            <h1 className="text-2xl font-bold tracking-wide">
              RepoPilot<span className="text-[#B14A62]">AI</span>
            </h1>

            <p className="text-[10px] uppercase tracking-[0.25em] text-[#B98A91]">
              Intelligent Code Intelligence
            </p>
          </div>
        </div>

        {/* Card */}
        <div className="glass-panel rounded-3xl border border-[#70404D]/30 p-7 shadow-2xl shadow-black/30 sm:p-9">

          <div className="mb-7 flex h-14 w-14 items-center justify-center rounded-2xl border border-[#B14A62]/20 bg-[#8B263D]/15 text-[#D8B7A0]">
            <ShieldCheck size={27} />
          </div>

          <p className="mb-3 text-xs font-semibold uppercase tracking-[0.25em] text-[#B14A62]">
            Account Recovery
          </p>

          <h2 className="mb-3 text-3xl font-bold">
            Forgot password?
          </h2>

          <p className="text-sm leading-6 text-[#B98A91]">
            Don't worry. Enter your registered email address and we'll
            help you recover access to your account.
          </p>

          {!submitted ? (
            <form onSubmit={handleSubmit} className="mt-8 space-y-5">

              <div>
                <label
                  htmlFor="email"
                  className="mb-2 block text-sm font-medium"
                >
                  Email Address
                </label>

                <div className="relative">
                  <Mail
                    size={18}
                    className="absolute left-4 top-1/2 -translate-y-1/2 text-[#B98A91]"
                  />

                  <input
                    id="email"
                    type="email"
                    placeholder="name@example.com"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    required
                    autoComplete="email"
                    className="w-full rounded-xl border border-[#70404D]/40 bg-[#160A0F]/80 py-3.5 pl-11 pr-4 text-[#F4EBDD] outline-none transition-all placeholder:text-[#B98A91]/50 focus:border-[#B14A62] focus:ring-2 focus:ring-[#8B263D]/20"
                  />
                </div>
              </div>

              {error && (
                <div
                  role="alert"
                  className="flex items-start gap-2 rounded-xl border border-[#B14A62]/30 bg-[#8B263D]/10 p-3 text-sm text-[#E8A7B2]"
                >
                  <AlertCircle size={17} className="mt-0.5 shrink-0" />
                  <span>{error}</span>
                </div>
              )}

              <button
                type="submit"
                disabled={loading}
                className="flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-[#5B1728] to-[#8B263D] py-3.5 font-semibold text-[#F4EBDD] shadow-lg shadow-[#5B1728]/20 transition-all hover:from-[#713047] hover:to-[#A3334D] disabled:cursor-not-allowed disabled:opacity-60"
              >
                {loading ? 'Processing...' : 'Send Reset Link'}
                {!loading && <ArrowRight size={18} />}
              </button>

            </form>
          ) : (
            <div
              role="status"
              className="mt-8 rounded-xl border border-[#B14A62]/30 bg-[#8B263D]/10 p-5"
            >
              <CheckCircle2
                size={28}
                className="mb-3 text-[#D8B7A0]"
              />

              <h3 className="mb-2 font-semibold">
                Request submitted
              </h3>

              <p className="text-sm leading-6 text-[#B98A91]">
                Your password reset request has been submitted.
              </p>
            </div>
          )}

          <div className="mt-8 border-t border-[#70404D]/30 pt-6">
            <Link
              to="/login"
              className="flex items-center justify-center gap-2 text-sm font-semibold text-[#D8B7A0] transition-colors hover:text-[#F4EBDD]"
            >
              <ArrowLeft size={17} />
              Back to Sign In
            </Link>
          </div>
        </div>

        <p className="mt-6 text-center text-xs text-[#B98A91]/50">
          © 2026 RepoPilot AI. All rights reserved.
        </p>

      </div>
    </div>
  );
}

export default ForgotPassword;

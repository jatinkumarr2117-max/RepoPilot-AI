import { useState, type FormEvent } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import axios from 'axios';

import {
  GitBranch,
  Mail,
  Lock,
  Eye,
  EyeOff,
  ArrowRight,
  ShieldCheck,
  Sparkles,
} from 'lucide-react';

import { useAuth } from '../context/AuthContext';

function Login() {
  const navigate = useNavigate();
  const { login } = useAuth();

  const [showPassword, setShowPassword] = useState(false);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [rememberMe, setRememberMe] = useState(false);

  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();

    setError('');
    setIsLoading(true);

    try {
      await login({
        email: email.trim(),
        password,
      });

      navigate('/', { replace: true });
    } catch (err: unknown) {
      if (axios.isAxiosError(err)) {
        setError(
          err.response?.data?.detail ||
          err.response?.data?.message ||
          'Unable to sign in. Please check your credentials.'
        );
      } else {
        setError('Something went wrong. Please try again.');
      }
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="relative flex min-h-screen items-center justify-center overflow-hidden bg-[#160A0F] px-4 py-10">

      {/* Background effects */}
      <div className="pointer-events-none absolute -left-40 -top-40 h-96 w-96 rounded-full bg-[#8B263D]/20 blur-[120px]" />
      <div className="pointer-events-none absolute -bottom-40 -right-40 h-96 w-96 rounded-full bg-[#5B1728]/30 blur-[120px]" />

      <div className="relative z-10 grid w-full max-w-5xl overflow-hidden rounded-3xl border border-[#B14A62]/20 bg-[#260D17]/80 shadow-2xl backdrop-blur-xl lg:grid-cols-2">

        {/* LEFT PANEL */}
        <div className="relative hidden flex-col justify-between overflow-hidden bg-gradient-to-br from-[#5B1728] via-[#351923] to-[#160A0F] p-12 lg:flex">

          <div className="flex items-center gap-3">
            <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-[#B14A62] text-white shadow-lg">
              <GitBranch size={25} />
            </div>

            <div>
              <h1 className="text-xl font-bold tracking-wide text-[#F4EBDD]">
                RepoPilot AI
              </h1>

              <p className="text-xs tracking-[0.2em] text-[#D8B7A0]">
                INTELLIGENT ENGINEERING
              </p>
            </div>
          </div>

          <div className="relative z-10">

            <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-[#D8B7A0]/20 bg-black/20 px-4 py-2 text-xs text-[#D8B7A0]">
              <Sparkles size={14} />
              AI-POWERED DEVELOPMENT
            </div>

            <h2 className="text-4xl font-bold leading-tight text-[#F4EBDD]">
              Understand your code.
              <br />

              <span className="text-[#D8B7A0]">
                Improve your workflow.
              </span>
            </h2>

            <p className="mt-6 max-w-sm leading-7 text-[#B98A91]">
              Investigate issues, understand repositories, review proposed
              changes and streamline software development with RepoPilot AI.
            </p>
          </div>

          <div className="flex items-center gap-2 text-xs text-[#B98A91]/70">
            <ShieldCheck size={15} />
            Intelligent repository engineering workspace
          </div>

          <div className="pointer-events-none absolute -bottom-32 -right-24 h-80 w-80 rounded-full border border-[#D8B7A0]/10" />
          <div className="pointer-events-none absolute -bottom-20 -right-12 h-56 w-56 rounded-full border border-[#D8B7A0]/10" />

        </div>

        {/* RIGHT PANEL */}
        <div className="flex flex-col justify-center p-7 sm:p-12">

          {/* Mobile logo */}
          <div className="mb-9 lg:hidden">
            <div className="flex items-center gap-3">

              <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-[#8B263D] text-white">
                <GitBranch size={23} />
              </div>

              <div>
                <h1 className="font-bold text-[#F4EBDD]">
                  RepoPilot AI
                </h1>

                <p className="text-[10px] tracking-widest text-[#B98A91]">
                  INTELLIGENT ENGINEERING
                </p>
              </div>

            </div>
          </div>

          {/* Heading */}
          <div className="mb-8">

            <p className="mb-3 text-xs font-semibold uppercase tracking-[0.25em] text-[#B14A62]">
              Welcome Back
            </p>

            <h2 className="text-3xl font-bold text-[#F4EBDD]">
              Sign in to your account
            </h2>

            <p className="mt-3 text-sm text-[#B98A91]">
              Enter your credentials to access your workspace.
            </p>

          </div>

          {/* Login form */}
          <form onSubmit={handleSubmit} className="space-y-5">

            {/* Email */}
            <div>

              <label className="mb-2 block text-sm font-medium text-[#F4EBDD]">
                Email Address
              </label>

              <div className="flex items-center rounded-xl border border-[#B14A62]/20 bg-[#160A0F]/70 transition focus-within:border-[#B14A62] focus-within:ring-2 focus-within:ring-[#8B263D]/20">

                <Mail className="ml-4 text-[#B98A91]" size={18} />

                <input
                  type="email"
                  required
                  autoComplete="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="you@example.com"
                  className="w-full bg-transparent px-4 py-4 text-sm text-[#F4EBDD] outline-none placeholder:text-[#B98A91]/50"
                />

              </div>
            </div>

            {/* Password */}
            <div>

              <label className="mb-2 block text-sm font-medium text-[#F4EBDD]">
                Password
              </label>

              <div className="flex items-center rounded-xl border border-[#B14A62]/20 bg-[#160A0F]/70 transition focus-within:border-[#B14A62] focus-within:ring-2 focus-within:ring-[#8B263D]/20">

                <Lock className="ml-4 text-[#B98A91]" size={18} />

                <input
                  type={showPassword ? 'text' : 'password'}
                  required
                  autoComplete="current-password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Enter your password"
                  className="w-full bg-transparent px-4 py-4 text-sm text-[#F4EBDD] outline-none placeholder:text-[#B98A91]/50"
                />

                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="mr-4 text-[#B98A91] transition hover:text-[#F4EBDD]"
                  aria-label={showPassword ? 'Hide password' : 'Show password'}
                >
                  {showPassword ? (
                    <EyeOff size={18} />
                  ) : (
                    <Eye size={18} />
                  )}
                </button>

              </div>
            </div>

            {/* Remember me and forgot password */}
            <div className="flex items-center justify-between gap-3 text-sm">

              <label className="flex cursor-pointer items-center gap-2 text-[#B98A91]">

                <input
                  type="checkbox"
                  checked={rememberMe}
                  onChange={(e) => setRememberMe(e.target.checked)}
                  className="accent-[#8B263D]"
                />

                Remember me

              </label>

              <Link
                to="/forgot-password"
                className="text-[#D8B7A0] transition hover:text-[#F4EBDD]"
              >
                Forgot password?
              </Link>

            </div>

            {/* API error */}
            {error && (
              <div
                role="alert"
                className="rounded-xl border border-[#B14A62]/40 bg-[#8B263D]/15 px-4 py-3 text-sm text-[#F4B7C0]"
              >
                {error}
              </div>
            )}

            {/* Sign in button */}
            <button
              type="submit"
              disabled={isLoading}
              className="group flex w-full items-center justify-center gap-3 rounded-xl bg-gradient-to-r from-[#8B263D] to-[#5B1728] py-4 text-sm font-semibold text-[#F4EBDD] shadow-lg shadow-[#8B263D]/20 transition hover:-translate-y-0.5 hover:shadow-xl hover:shadow-[#8B263D]/30 disabled:cursor-not-allowed disabled:opacity-60 disabled:hover:translate-y-0"
            >
              {isLoading ? 'Signing in...' : 'Sign In'}

              {!isLoading && (
                <ArrowRight
                  size={18}
                  className="transition group-hover:translate-x-1"
                />
              )}

            </button>

          </form>

          {/* Register link */}
          <div className="mt-8 border-t border-[#B14A62]/15 pt-6 text-center">

            <p className="text-sm text-[#B98A91]">
              New to RepoPilot AI?{' '}

              <Link
                to="/register"
                className="font-semibold text-[#D8B7A0] transition hover:text-[#F4EBDD]"
              >
                Create account
              </Link>
            </p>

          </div>

          {/* Footer */}
          <p className="mt-8 text-center text-[10px] tracking-wider text-[#B98A91]/40">
            REPOPILOT AI · INTELLIGENT ENGINEERING
          </p>

        </div>
      </div>
    </div>
  );
}

export default Login;
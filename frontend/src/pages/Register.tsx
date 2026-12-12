import { useState, type FormEvent } from 'react';
import { Link, useNavigate } from 'react-router-dom';

import { useAuth } from '../context/AuthContext';

import {
  User,
  Mail,
  Lock,
  Eye,
  EyeOff,
  ArrowRight,
  GitBranch,
  ShieldCheck,
  Sparkles,
} from 'lucide-react';

function Register() {
  const navigate = useNavigate();
  const { register } = useAuth();

  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);

  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [acceptedTerms, setAcceptedTerms] = useState(false);

  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setError('');

    if (password !== confirmPassword) {
      setError('Passwords do not match.');
      return;
    }

    if (password.length < 8) {
      setError('Password must contain at least 8 characters.');
      return;
    }

    if (!acceptedTerms) {
      setError('Please accept the terms and conditions.');
      return;
    }

    if (!fullName.trim()) {
      setError('Please enter your full name.');
      return;
    }

    setLoading(true);

    try {
      await register({
        name: fullName.trim(),
        email: email.trim(),
        password,
      });

      navigate('/verify-email', {
        state: { email: email.trim() },
      });

    } catch (err: unknown) {
      if (
        typeof err === 'object' &&
        err !== null &&
        'response' in err
      ) {
        const apiError = err as {
          response?: {
            data?: {
              detail?: string;
              message?: string;
            };
          };
        };

        setError(
          apiError.response?.data?.detail ||
          apiError.response?.data?.message ||
          'Registration failed. Please try again.'
        );
      } else {
        setError(
          'Unable to connect to the server. Please check your backend connection.'
        );
      }
    } finally {
      setLoading(false);
    }
  };

  const inputClass =
    'w-full bg-[#160A0F]/80 border border-[#70404D]/40 rounded-xl py-3.5 pl-11 pr-12 text-[#F4EBDD] placeholder:text-[#B98A91]/50 outline-none transition-all focus:border-[#B14A62] focus:ring-2 focus:ring-[#8B263D]/20';

  return (
    <div className="min-h-screen bg-[#160A0F] text-[#F4EBDD] flex items-center justify-center p-5 relative overflow-hidden">

      {/* Background effects */}
      <div className="absolute inset-0 pointer-events-none">
        <div className="absolute -top-40 -right-40 w-96 h-96 bg-[#8B263D]/15 blur-[120px] rounded-full" />

        <div className="absolute -bottom-40 -left-40 w-96 h-96 bg-[#5B1728]/20 blur-[120px] rounded-full" />

        <div
          className="absolute inset-0 opacity-[0.04]"
          style={{
            backgroundImage:
              'linear-gradient(#B98A91 1px, transparent 1px), linear-gradient(90deg, #B98A91 1px, transparent 1px)',
            backgroundSize: '45px 45px',
          }}
        />
      </div>

      <div className="relative z-10 w-full max-w-6xl grid lg:grid-cols-2 gap-10 items-center">

        {/* Left panel */}
        <div className="hidden lg:flex flex-col justify-center px-8">

          <div className="flex items-center gap-3 mb-12">
            <div className="w-12 h-12 rounded-xl bg-[#5B1728] border border-[#B14A62]/40 flex items-center justify-center">
              <GitBranch size={25} />
            </div>

            <div>
              <h1 className="text-2xl font-bold tracking-wide">
                RepoPilot<span className="text-[#B14A62]">AI</span>
              </h1>

              <p className="text-xs text-[#B98A91] tracking-[0.25em] uppercase">
                Intelligent Code Intelligence
              </p>
            </div>
          </div>

          <div className="max-w-lg">
            <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full border border-[#8B263D]/40 bg-[#351923]/50 text-[#D8B7A0] text-xs mb-7">
              <Sparkles size={14} />
              Start your development journey
            </div>

            <h2 className="text-5xl font-bold leading-tight mb-6">
              Build smarter.
              <br />

              <span className="text-[#B14A62]">
                Ship with confidence.
              </span>
            </h2>

            <p className="text-[#B98A91] leading-7 text-base max-w-md">
              Create your RepoPilot AI account and explore an intelligent
              workspace designed to investigate bugs, review code changes,
              and improve software quality.
            </p>
          </div>

          <div className="grid grid-cols-2 gap-4 mt-14 max-w-md">

            <div className="glass-panel rounded-2xl p-5">
              <ShieldCheck className="text-[#B14A62] mb-3" size={24} />

              <h3 className="font-semibold text-sm mb-1">
                Secure Workspace
              </h3>

              <p className="text-xs text-[#B98A91]">
                Designed with controlled repository access.
              </p>
            </div>

            <div className="glass-panel rounded-2xl p-5">
              <GitBranch className="text-[#B14A62] mb-3" size={24} />

              <h3 className="font-semibold text-sm mb-1">
                Code Intelligence
              </h3>

              <p className="text-xs text-[#B98A91]">
                A unified environment for code investigation.
              </p>
            </div>

          </div>
        </div>

        {/* Registration form */}
        <div className="w-full max-w-md mx-auto">

          {/* Mobile logo */}
          <div className="flex lg:hidden items-center justify-center gap-3 mb-8">
            <div className="w-11 h-11 rounded-xl bg-[#5B1728] flex items-center justify-center">
              <GitBranch size={23} />
            </div>

            <h1 className="text-2xl font-bold">
              RepoPilot<span className="text-[#B14A62]">AI</span>
            </h1>
          </div>

          <div className="glass-panel rounded-3xl p-7 sm:p-9 border border-[#70404D]/30 shadow-2xl shadow-black/30">

            <div className="mb-8">
              <p className="text-[#B14A62] text-xs uppercase tracking-[0.25em] font-semibold mb-3">
                Get Started
              </p>

              <h2 className="text-3xl font-bold mb-2">
                Create account
              </h2>

              <p className="text-sm text-[#B98A91]">
                Set up your RepoPilot AI workspace.
              </p>
            </div>

            <form onSubmit={handleSubmit} className="space-y-5">

              {/* Full name */}
              <div>
                <label className="block text-sm font-medium mb-2">
                  Full Name
                </label>

                <div className="relative">
                  <User
                    size={18}
                    className="absolute left-4 top-1/2 -translate-y-1/2 text-[#B98A91]"
                  />

                  <input
                    type="text"
                    placeholder="Enter your full name"
                    value={fullName}
                    onChange={(e) => setFullName(e.target.value)}
                    className={inputClass}
                    required
                    autoComplete="name"
                  />
                </div>
              </div>

              {/* Email */}
              <div>
                <label className="block text-sm font-medium mb-2">
                  Email Address
                </label>

                <div className="relative">
                  <Mail
                    size={18}
                    className="absolute left-4 top-1/2 -translate-y-1/2 text-[#B98A91]"
                  />

                  <input
                    type="email"
                    placeholder="name@example.com"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    className={inputClass}
                    required
                    autoComplete="email"
                  />
                </div>
              </div>

              {/* Password */}
              <div>
                <label className="block text-sm font-medium mb-2">
                  Password
                </label>

                <div className="relative">
                  <Lock
                    size={18}
                    className="absolute left-4 top-1/2 -translate-y-1/2 text-[#B98A91]"
                  />

                  <input
                    type={showPassword ? 'text' : 'password'}
                    placeholder="Minimum 8 characters"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    className={inputClass}
                    required
                    minLength={8}
                    autoComplete="new-password"
                  />

                  <button
                    type="button"
                    onClick={() => setShowPassword(!showPassword)}
                    className="absolute right-4 top-1/2 -translate-y-1/2 text-[#B98A91] hover:text-[#F4EBDD]"
                    aria-label={showPassword ? 'Hide password' : 'Show password'}
                  >
                    {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                  </button>
                </div>
              </div>

              {/* Confirm password */}
              <div>
                <label className="block text-sm font-medium mb-2">
                  Confirm Password
                </label>

                <div className="relative">
                  <Lock
                    size={18}
                    className="absolute left-4 top-1/2 -translate-y-1/2 text-[#B98A91]"
                  />

                  <input
                    type={showConfirmPassword ? 'text' : 'password'}
                    placeholder="Re-enter your password"
                    value={confirmPassword}
                    onChange={(e) => setConfirmPassword(e.target.value)}
                    className={inputClass}
                    required
                    autoComplete="new-password"
                  />

                  <button
                    type="button"
                    onClick={() =>
                      setShowConfirmPassword(!showConfirmPassword)
                    }
                    className="absolute right-4 top-1/2 -translate-y-1/2 text-[#B98A91] hover:text-[#F4EBDD]"
                    aria-label={
                      showConfirmPassword
                        ? 'Hide confirm password'
                        : 'Show confirm password'
                    }
                  >
                    {showConfirmPassword ? (
                      <EyeOff size={18} />
                    ) : (
                      <Eye size={18} />
                    )}
                  </button>
                </div>
              </div>

              {/* Terms */}
              <div className="flex items-start gap-3 pt-1">
                <input
                  type="checkbox"
                  id="terms"
                  checked={acceptedTerms}
                  onChange={(e) => setAcceptedTerms(e.target.checked)}
                  className="mt-1 accent-[#8B263D]"
                />

                <label
                  htmlFor="terms"
                  className="text-xs text-[#B98A91] leading-5"
                >
                  I agree to the Terms of Service and Privacy Policy.
                </label>
              </div>

              {/* Error message */}
              {error && (
                <div
                  role="alert"
                  className="rounded-xl border border-[#B14A62]/30 bg-[#8B263D]/10 px-4 py-3 text-sm text-[#E8A7B2]"
                >
                  {error}
                </div>
              )}

              {/* Submit */}
              <button
                type="submit"
                disabled={loading}
                className="w-full flex items-center justify-center gap-2 py-3.5 rounded-xl bg-gradient-to-r from-[#5B1728] to-[#8B263D] hover:from-[#713047] hover:to-[#A3334D] text-[#F4EBDD] font-semibold transition-all duration-300 shadow-lg shadow-[#5B1728]/20 disabled:opacity-60"
              >
                {loading ? 'Creating account...' : 'Create Account'}

                {!loading && <ArrowRight size={18} />}
              </button>

            </form>

            <div className="mt-7 pt-6 border-t border-[#70404D]/30 text-center">
              <p className="text-sm text-[#B98A91]">
                Already have an account?{' '}

                <Link
                  to="/login"
                  className="text-[#D8B7A0] font-semibold hover:text-[#F4EBDD] transition-colors"
                >
                  Sign in
                </Link>
              </p>
            </div>

          </div>

          <p className="text-center text-xs text-[#B98A91]/50 mt-6">
            © 2026 RepoPilot AI. All rights reserved.
          </p>

        </div>
      </div>
    </div>
  );
}

export default Register;
import api from './api';

import type {
  User,
  LoginRequest,
  RegisterRequest,
  AuthResponse,
  ForgotPasswordRequest,
  ResetPasswordRequest,
  VerifyEmailRequest,
} from '../types/auth';

const authService = {
  // Login
  login: async (data: LoginRequest): Promise<AuthResponse> => {
    const response = await api.post<AuthResponse>(
      '/auth/login',
      data
    );

    return response.data;
  },

  // Register
  register: async (data: RegisterRequest): Promise<AuthResponse> => {
    const response = await api.post<AuthResponse>(
      '/auth/register',
      data
    );

    return response.data;
  },

  // Get current user
  getCurrentUser: async (): Promise<User> => {
    const response = await api.get<User>('/auth/me');

    return response.data;
  },

  // Verify email
  verifyEmail: async (data: VerifyEmailRequest): Promise<void> => {
    await api.post('/auth/verify-email', data);
  },

  // Forgot password
  forgotPassword: async (
    data: ForgotPasswordRequest
  ): Promise<void> => {
    await api.post('/auth/forgot-password', data);
  },

  // Reset password
  resetPassword: async (
    data: ResetPasswordRequest
  ): Promise<void> => {
    await api.post('/auth/reset-password', data);
  },

  // Logout
  logout: async (): Promise<void> => {
    await api.post('/auth/logout');
  },
};

export default authService;
/**
 * MaxFinder API Client
 * Centralized API communication layer for the frontend
 */

import axios, { AxiosInstance, AxiosError } from 'axios';

// API base URL - use environment variable or default based on environment
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL ||
  (typeof window !== 'undefined' && window.location.hostname !== 'localhost'
    ? '/api'  // Use relative path in production (Vercel)
    : 'http://localhost:8000'); // Use localhost in development

// Create axios instance with default config
const apiClient: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 10000, // 10 seconds
});

// Request interceptor to add auth token
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
apiClient.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    if (error.response?.status === 401) {
      // Token expired or invalid - redirect to login
      localStorage.removeItem('access_token');
      if (typeof window !== 'undefined') {
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

// Type definitions
export interface Deal {
  id: number;
  title: string;
  retailer: string;
  originalPrice: number;
  currentPrice: number;
  discount: number;
  imageUrl: string;
  productUrl: string;
  size: string;
  inStock: boolean;
  savingsAmount: number;
  dealStart?: string;
}

export interface DealFilters {
  min_discount?: number;
  max_discount?: number;
  size_uk?: string;
  retailer?: string;
  in_stock?: boolean;
  limit?: number;
  offset?: number;
}

export interface DealsResponse {
  deals: Deal[];
  total: number;
  filters: DealFilters;
}

export interface User {
  id: number;
  email: string;
  preferred_sizes: string;
  min_discount: number;
  email_notifications: boolean;
  push_notifications: boolean;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
}

export interface WatchlistItem {
  watchlist_id: number;
  product_id: number;
  title: string;
  size_uk: number;
  target_price?: number;
  current_price?: number;
  original_price?: number;
  discount_percentage?: number;
  image_url: string;
  product_url: string;
  added_at: string;
  in_deal: boolean;
}

// API Methods

/**
 * Deals API
 */
export const dealsAPI = {
  /**
   * Get all deals with optional filters
   */
  async getDeals(filters?: DealFilters): Promise<DealsResponse> {
    const response = await apiClient.get('/api/v1/deals', { params: filters });
    return response.data;
  },

  /**
   * Get a specific deal by ID
   */
  async getDeal(id: number): Promise<Deal> {
    const response = await apiClient.get(`/api/v1/deals/${id}`);
    return response.data;
  },

  /**
   * Get deals summary statistics
   */
  async getSummary(): Promise<any> {
    const response = await apiClient.get('/api/v1/deals/stats/summary');
    return response.data;
  },
};

/**
 * Authentication API
 */
export const authAPI = {
  /**
   * Register a new user
   */
  async register(email: string, password: string, preferredSizes?: string, minDiscount?: number): Promise<AuthResponse> {
    const response = await apiClient.post('/api/v1/auth/register', {
      email,
      password,
      preferred_sizes: preferredSizes || '8,8.5,9',
      min_discount: minDiscount || 30,
    });

    // Save token to localStorage
    if (response.data.access_token) {
      localStorage.setItem('access_token', response.data.access_token);
    }

    return response.data;
  },

  /**
   * Login user
   */
  async login(email: string, password: string): Promise<AuthResponse> {
    const response = await apiClient.post('/api/v1/auth/login', {
      email,
      password,
    });

    // Save token to localStorage
    if (response.data.access_token) {
      localStorage.setItem('access_token', response.data.access_token);
    }

    return response.data;
  },

  /**
   * Logout user
   */
  logout(): void {
    localStorage.removeItem('access_token');
    if (typeof window !== 'undefined') {
      window.location.href = '/';
    }
  },

  /**
   * Get current user profile
   */
  async getProfile(): Promise<User> {
    const response = await apiClient.get('/api/v1/auth/me');
    return response.data;
  },

  /**
   * Update user profile
   */
  async updateProfile(updates: Partial<User>): Promise<User> {
    const response = await apiClient.put('/api/v1/auth/profile', updates);
    return response.data;
  },

  /**
   * Check if user is authenticated
   */
  isAuthenticated(): boolean {
    return !!localStorage.getItem('access_token');
  },
};

/**
 * Watchlist API
 */
export const watchlistAPI = {
  /**
   * Get user's watchlist
   */
  async getWatchlist(): Promise<{ watchlist: WatchlistItem[]; count: number }> {
    const response = await apiClient.get('/api/v1/auth/watchlist');
    return response.data;
  },

  /**
   * Add product to watchlist
   */
  async addToWatchlist(productId: number, sizeUk: number, targetPrice?: number): Promise<any> {
    const response = await apiClient.post('/api/v1/auth/watchlist', {
      product_id: productId,
      size_uk: sizeUk,
      target_price: targetPrice,
    });
    return response.data;
  },

  /**
   * Remove product from watchlist
   */
  async removeFromWatchlist(watchlistId: number): Promise<any> {
    const response = await apiClient.delete(`/api/v1/auth/watchlist/${watchlistId}`);
    return response.data;
  },
};

/**
 * Health check
 */
export const healthAPI = {
  async checkStatus(): Promise<{ status: string; service: string }> {
    const response = await apiClient.get('/health');
    return response.data;
  },
};

export default {
  deals: dealsAPI,
  auth: authAPI,
  watchlist: watchlistAPI,
  health: healthAPI,
};

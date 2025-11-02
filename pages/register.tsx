import { useState } from 'react'
import { useRouter } from 'next/router'
import Link from 'next/link'
import Layout from '../components/layout/Layout'
import { authAPI } from '../lib/api'

export default function Register() {
  const router = useRouter()
  const [formData, setFormData] = useState({
    email: '',
    password: '',
    confirmPassword: '',
    preferredSizes: '8,8.5,9',
    minDiscount: 30
  })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setError(null)

    // Validate passwords match
    if (formData.password !== formData.confirmPassword) {
      setError('Passwords do not match')
      setLoading(false)
      return
    }

    // Validate password strength
    if (formData.password.length < 8) {
      setError('Password must be at least 8 characters long')
      setLoading(false)
      return
    }

    try {
      await authAPI.register(
        formData.email,
        formData.password,
        formData.preferredSizes,
        formData.minDiscount
      )
      router.push('/')
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Registration failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <Layout>
      <div className="max-w-md mx-auto mt-16 p-8 bg-white rounded-lg shadow-lg">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-nike-black mb-2">Create Account</h1>
          <p className="text-nike-gray">Join MaxFinder to get personalized deal alerts</p>
        </div>

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded mb-6">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-6">
          <div>
            <label htmlFor="email" className="block text-sm font-bold mb-2">
              Email
            </label>
            <input
              type="email"
              id="email"
              required
              value={formData.email}
              onChange={(e) => setFormData({ ...formData, email: e.target.value })}
              className="w-full px-4 py-2 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-nike-orange"
              placeholder="your.email@example.com"
            />
          </div>

          <div>
            <label htmlFor="password" className="block text-sm font-bold mb-2">
              Password
            </label>
            <input
              type="password"
              id="password"
              required
              value={formData.password}
              onChange={(e) => setFormData({ ...formData, password: e.target.value })}
              className="w-full px-4 py-2 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-nike-orange"
              placeholder="••••••••"
            />
            <p className="text-xs text-nike-gray mt-1">
              Must be at least 8 characters with uppercase, lowercase, number, and special character
            </p>
          </div>

          <div>
            <label htmlFor="confirmPassword" className="block text-sm font-bold mb-2">
              Confirm Password
            </label>
            <input
              type="password"
              id="confirmPassword"
              required
              value={formData.confirmPassword}
              onChange={(e) => setFormData({ ...formData, confirmPassword: e.target.value })}
              className="w-full px-4 py-2 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-nike-orange"
              placeholder="••••••••"
            />
          </div>

          <div>
            <label htmlFor="preferredSizes" className="block text-sm font-bold mb-2">
              Preferred Sizes (UK)
            </label>
            <input
              type="text"
              id="preferredSizes"
              value={formData.preferredSizes}
              onChange={(e) => setFormData({ ...formData, preferredSizes: e.target.value })}
              className="w-full px-4 py-2 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-nike-orange"
              placeholder="8,8.5,9"
            />
            <p className="text-xs text-nike-gray mt-1">
              Comma-separated (e.g., 8,8.5,9)
            </p>
          </div>

          <div>
            <label htmlFor="minDiscount" className="block text-sm font-bold mb-2">
              Minimum Discount (%)
            </label>
            <select
              id="minDiscount"
              value={formData.minDiscount}
              onChange={(e) => setFormData({ ...formData, minDiscount: parseInt(e.target.value) })}
              className="w-full px-4 py-2 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-nike-orange"
            >
              <option value="30">30%</option>
              <option value="40">40%</option>
              <option value="50">50%</option>
              <option value="60">60%</option>
            </select>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full bg-nike-orange text-white font-bold py-3 px-6 rounded hover:bg-opacity-90 disabled:opacity-50 disabled:cursor-not-allowed transition-all"
          >
            {loading ? 'Creating Account...' : 'Create Account'}
          </button>
        </form>

        <div className="mt-6 text-center">
          <p className="text-nike-gray">
            Already have an account?{' '}
            <Link href="/login" className="text-nike-orange hover:underline font-bold">
              Login
            </Link>
          </p>
        </div>
      </div>
    </Layout>
  )
}

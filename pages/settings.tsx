import { useState, useEffect } from 'react'
import { useRouter } from 'next/router'
import Layout from '../components/layout/Layout'
import { authAPI, type User } from '../lib/api'

export default function Settings() {
  const router = useRouter()
  const [user, setUser] = useState<User | null>(null)
  const [formData, setFormData] = useState({
    preferred_sizes: '',
    min_discount: 30,
    email_notifications: true,
    push_notifications: false
  })
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState<string | null>(null)

  useEffect(() => {
    // Check authentication
    if (!authAPI.isAuthenticated()) {
      router.push('/login')
      return
    }

    fetchProfile()
  }, [])

  const fetchProfile = async () => {
    try {
      setLoading(true)
      const profile = await authAPI.getProfile()
      setUser(profile)
      setFormData({
        preferred_sizes: profile.preferred_sizes,
        min_discount: profile.min_discount,
        email_notifications: profile.email_notifications,
        push_notifications: profile.push_notifications
      })
    } catch (err: any) {
      setError('Failed to load profile')
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setSaving(true)
    setError(null)
    setSuccess(null)

    try {
      const updated = await authAPI.updateProfile(formData)
      setUser(updated)
      setSuccess('Settings saved successfully!')
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to save settings')
    } finally {
      setSaving(false)
    }
  }

  const handleLogout = () => {
    authAPI.logout()
  }

  if (loading) {
    return (
      <Layout>
        <div className="flex justify-center items-center h-64">
          <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-nike-orange"></div>
        </div>
      </Layout>
    )
  }

  return (
    <Layout>
      <div className="max-w-2xl mx-auto">
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-nike-black mb-2">Settings</h1>
          <p className="text-nike-gray">Manage your preferences and notification settings</p>
        </div>

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded mb-6">
            {error}
          </div>
        )}

        {success && (
          <div className="bg-green-50 border border-green-200 text-green-700 px-4 py-3 rounded mb-6">
            {success}
          </div>
        )}

        <div className="bg-white p-8 rounded-lg shadow-md mb-6">
          <h2 className="text-2xl font-bold mb-6">Account Information</h2>
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-bold text-nike-gray mb-1">Email</label>
              <p className="text-nike-black">{user?.email}</p>
            </div>
            <div>
              <label className="block text-sm font-bold text-nike-gray mb-1">Member Since</label>
              <p className="text-nike-black">Account Active</p>
            </div>
          </div>
        </div>

        <form onSubmit={handleSubmit} className="bg-white p-8 rounded-lg shadow-md space-y-6">
          <h2 className="text-2xl font-bold mb-6">Deal Preferences</h2>

          <div>
            <label htmlFor="preferred_sizes" className="block text-sm font-bold mb-2">
              Preferred Sizes (UK)
            </label>
            <input
              type="text"
              id="preferred_sizes"
              value={formData.preferred_sizes}
              onChange={(e) => setFormData({ ...formData, preferred_sizes: e.target.value })}
              className="w-full px-4 py-2 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-nike-orange"
              placeholder="8,8.5,9"
            />
            <p className="text-xs text-nike-gray mt-1">
              Comma-separated sizes (e.g., 8,8.5,9)
            </p>
          </div>

          <div>
            <label htmlFor="min_discount" className="block text-sm font-bold mb-2">
              Minimum Discount (%)
            </label>
            <select
              id="min_discount"
              value={formData.min_discount}
              onChange={(e) => setFormData({ ...formData, min_discount: parseInt(e.target.value) })}
              className="w-full px-4 py-2 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-nike-orange"
            >
              <option value="30">30%</option>
              <option value="40">40%</option>
              <option value="50">50%</option>
              <option value="60">60%</option>
              <option value="70">70%</option>
            </select>
            <p className="text-xs text-nike-gray mt-1">
              Only show deals with at least this discount percentage
            </p>
          </div>

          <h2 className="text-2xl font-bold mb-6 mt-8">Notifications</h2>

          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <label htmlFor="email_notifications" className="font-bold text-nike-black">
                  Email Notifications
                </label>
                <p className="text-sm text-nike-gray">
                  Receive daily email digest of new deals
                </p>
              </div>
              <input
                type="checkbox"
                id="email_notifications"
                checked={formData.email_notifications}
                onChange={(e) => setFormData({ ...formData, email_notifications: e.target.checked })}
                className="w-6 h-6 text-nike-orange focus:ring-nike-orange"
              />
            </div>

            <div className="flex items-center justify-between">
              <div>
                <label htmlFor="push_notifications" className="font-bold text-nike-black">
                  Push Notifications
                </label>
                <p className="text-sm text-nike-gray">
                  Get instant alerts for watchlist price drops
                </p>
              </div>
              <input
                type="checkbox"
                id="push_notifications"
                checked={formData.push_notifications}
                onChange={(e) => setFormData({ ...formData, push_notifications: e.target.checked })}
                className="w-6 h-6 text-nike-orange focus:ring-nike-orange"
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={saving}
            className="w-full bg-nike-orange text-white font-bold py-3 px-6 rounded hover:bg-opacity-90 disabled:opacity-50 disabled:cursor-not-allowed transition-all"
          >
            {saving ? 'Saving...' : 'Save Settings'}
          </button>
        </form>

        <div className="mt-8 text-center">
          <button
            onClick={handleLogout}
            className="text-red-500 hover:text-red-700 font-bold"
          >
            Logout
          </button>
        </div>
      </div>
    </Layout>
  )
}

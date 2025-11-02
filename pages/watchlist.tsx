import { useState, useEffect } from 'react'
import { useRouter } from 'next/router'
import Layout from '../components/layout/Layout'
import { watchlistAPI, authAPI, type WatchlistItem } from '../lib/api'

export default function Watchlist() {
  const router = useRouter()
  const [watchlist, setWatchlist] = useState<WatchlistItem[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    // Check authentication
    if (!authAPI.isAuthenticated()) {
      router.push('/login')
      return
    }

    fetchWatchlist()
  }, [])

  const fetchWatchlist = async () => {
    try {
      setLoading(true)
      setError(null)
      const response = await watchlistAPI.getWatchlist()
      setWatchlist(response.watchlist)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load watchlist')
    } finally {
      setLoading(false)
    }
  }

  const handleRemove = async (watchlistId: number) => {
    try {
      await watchlistAPI.removeFromWatchlist(watchlistId)
      setWatchlist(watchlist.filter(item => item.watchlist_id !== watchlistId))
    } catch (err: any) {
      alert('Failed to remove item from watchlist')
    }
  }

  return (
    <Layout>
      <div className="max-w-6xl mx-auto">
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-nike-black mb-2">My Watchlist</h1>
          <p className="text-nike-gray">Track your favorite Air Max 1 sneakers and get notified of price drops</p>
        </div>

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded mb-6">
            {error}
          </div>
        )}

        {loading ? (
          <div className="flex justify-center items-center h-64">
            <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-nike-orange"></div>
          </div>
        ) : watchlist.length === 0 ? (
          <div className="text-center py-16 bg-white rounded-lg">
            <h3 className="text-2xl font-bold text-nike-gray mb-4">
              Your watchlist is empty
            </h3>
            <p className="text-nike-gray mb-6">
              Start adding products to your watchlist to track price drops!
            </p>
            <a
              href="/"
              className="inline-block bg-nike-orange text-white font-bold py-3 px-6 rounded hover:bg-opacity-90"
            >
              Browse Deals
            </a>
          </div>
        ) : (
          <div className="space-y-4">
            {watchlist.map((item) => (
              <div
                key={item.watchlist_id}
                className="bg-white p-6 rounded-lg shadow-md hover:shadow-lg transition-shadow flex gap-6"
              >
                <div className="w-32 h-32 flex-shrink-0">
                  <img
                    src={item.image_url}
                    alt={item.title}
                    className="w-full h-full object-cover rounded"
                  />
                </div>

                <div className="flex-grow">
                  <h3 className="text-xl font-bold text-nike-black mb-2">{item.title}</h3>
                  <p className="text-sm text-nike-gray mb-3">Size: UK {item.size_uk}</p>

                  <div className="flex items-center gap-4 mb-3">
                    {item.in_deal ? (
                      <>
                        <span className="text-2xl font-bold text-nike-orange">
                          £{item.current_price?.toFixed(2)}
                        </span>
                        <span className="text-lg text-nike-gray line-through">
                          £{item.original_price?.toFixed(2)}
                        </span>
                        <span className="bg-nike-orange text-white px-3 py-1 rounded-full text-sm font-bold">
                          {item.discount_percentage?.toFixed(0)}% OFF
                        </span>
                      </>
                    ) : (
                      <span className="text-nike-gray">Not currently on sale</span>
                    )}
                  </div>

                  {item.target_price && (
                    <p className="text-sm text-nike-gray mb-2">
                      Target price: £{item.target_price.toFixed(2)}
                      {item.current_price && item.current_price <= item.target_price && (
                        <span className="ml-2 text-green-600 font-bold">✓ Price met!</span>
                      )}
                    </p>
                  )}

                  <p className="text-xs text-nike-gray">
                    Added {new Date(item.added_at).toLocaleDateString()}
                  </p>
                </div>

                <div className="flex flex-col gap-2">
                  {item.in_deal && (
                    <a
                      href={item.product_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="bg-nike-orange text-white px-4 py-2 rounded text-sm font-bold hover:bg-opacity-90"
                    >
                      View Deal
                    </a>
                  )}
                  <button
                    onClick={() => handleRemove(item.watchlist_id)}
                    className="border border-red-500 text-red-500 px-4 py-2 rounded text-sm font-bold hover:bg-red-50"
                  >
                    Remove
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </Layout>
  )
}

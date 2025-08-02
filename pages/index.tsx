import { useState, useEffect } from 'react'
import Layout from '../components/layout/Layout'
import DealCard from '../components/deals/DealCard'

interface Deal {
  id: string
  title: string
  retailer: string
  originalPrice: number
  currentPrice: number
  discount: number
  imageUrl: string
  productUrl: string
  size: string
  inStock: boolean
}

export default function Home() {
  const [deals, setDeals] = useState<Deal[]>([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState({
    minDiscount: 30,
    size: '',
    retailer: '',
    inStock: true
  })

  useEffect(() => {
    fetchDeals()
  }, [filter])

  const fetchDeals = async () => {
    try {
      setLoading(true)
      // Demo deals for now - will be replaced with real API
      const demoDeals: Deal[] = [
        {
          id: '1',
          title: 'Nike Air Max 1 \'87 White/University Red',
          retailer: 'Size?',
          originalPrice: 109.99,
          currentPrice: 76.99,
          discount: 30,
          imageUrl: 'https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=300&h=300&fit=crop',
          productUrl: '#',
          size: '8.5',
          inStock: true
        },
        {
          id: '2', 
          title: 'Nike Air Max 1 Essential Black/White',
          retailer: 'JD Sports',
          originalPrice: 94.99,
          currentPrice: 56.99,
          discount: 40,
          imageUrl: 'https://images.unsplash.com/photo-1549298916-b41d501d3772?w=300&h=300&fit=crop',
          productUrl: '#',
          size: '9',
          inStock: true
        },
        {
          id: '3',
          title: 'Nike Air Max 1 Premium Grey/Orange',
          retailer: 'End Clothing',
          originalPrice: 124.99,
          currentPrice: 74.99,
          discount: 40,
          imageUrl: 'https://images.unsplash.com/photo-1606107557195-0e29a4b5b4aa?w=300&h=300&fit=crop',
          productUrl: '#',
          size: '8',
          inStock: false
        }
      ]
      
      // Filter demo deals based on current filters
      let filteredDeals = demoDeals.filter(deal => {
        if (deal.discount < filter.minDiscount) return false
        if (filter.size && deal.size !== filter.size) return false
        if (filter.retailer && !deal.retailer.toLowerCase().includes(filter.retailer)) return false
        if (filter.inStock && !deal.inStock) return false
        return true
      })
      
      setDeals(filteredDeals)
    } catch (error) {
      console.error('Failed to fetch deals:', error)
    } finally {
      setLoading(false)
    }
  }

  return (
    <Layout>
      <div className="mb-8 text-center">
        <div className="flex justify-center items-center mb-6">
          <img 
            src="/logo/SVG/MF-Logo-Black.svg" 
            alt="MaxFinder Logo" 
            className="w-16 h-16 mr-4"
          />
          <div>
            <h1 className="text-5xl font-bold text-nike-black mb-2">
              MAXFINDER
            </h1>
            <p className="text-nike-orange text-xl font-bold tracking-wide">
              AIR MAX 1 DEAL HUNTER
            </p>
          </div>
        </div>
        <p className="text-nike-gray text-lg max-w-2xl mx-auto">
          Your personal Air Max 1 deal finder. We scan 50+ UK retailers daily to find you the best deals with minimum 30% discounts in your size (UK 8-9).
        </p>
        <div className="mt-4 flex justify-center space-x-8 text-sm text-nike-gray">
          <span>🔍 50+ UK Retailers</span>
          <span>💰 30%+ Discounts</span>
          <span>📏 Your Size Only</span>
          <span>📧 Daily Alerts</span>
        </div>
      </div>

      {/* Filters */}
      <div className="bg-white rounded-lg p-6 mb-8 shadow-lg">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div>
            <label className="block text-sm font-bold mb-2">Min Discount</label>
            <select
              value={filter.minDiscount}
              onChange={(e) => setFilter({...filter, minDiscount: parseInt(e.target.value)})}
              className="w-full border rounded px-3 py-2"
            >
              <option value="30">30%+</option>
              <option value="40">40%+</option>
              <option value="50">50%+</option>
              <option value="60">60%+</option>
            </select>
          </div>
          
          <div>
            <label className="block text-sm font-bold mb-2">Size</label>
            <select
              value={filter.size}
              onChange={(e) => setFilter({...filter, size: e.target.value})}
              className="w-full border rounded px-3 py-2"
            >
              <option value="">All Sizes</option>
              <option value="8">UK 8</option>
              <option value="8.5">UK 8.5</option>
              <option value="9">UK 9</option>
            </select>
          </div>
          
          <div>
            <label className="block text-sm font-bold mb-2">Retailer</label>
            <select
              value={filter.retailer}
              onChange={(e) => setFilter({...filter, retailer: e.target.value})}
              className="w-full border rounded px-3 py-2"
            >
              <option value="">All Retailers</option>
              <option value="size">Size?</option>
              <option value="jd">JD Sports</option>
              <option value="footlocker">Footlocker</option>
              <option value="office">Office</option>
            </select>
          </div>
          
          <div className="flex items-end">
            <label className="flex items-center">
              <input
                type="checkbox"
                checked={filter.inStock}
                onChange={(e) => setFilter({...filter, inStock: e.target.checked})}
                className="mr-2"
              />
              <span className="text-sm font-bold">In Stock Only</span>
            </label>
          </div>
        </div>
      </div>

      {/* Deals Grid */}
      {loading ? (
        <div className="flex justify-center items-center h-64">
          <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-nike-orange"></div>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
          {deals.map((deal) => (
            <DealCard key={deal.id} deal={deal} />
          ))}
        </div>
      )}
      
      {!loading && deals.length === 0 && (
        <div className="text-center py-16">
          <h3 className="text-2xl font-bold text-nike-gray mb-4">
            No deals found
          </h3>
          <p className="text-nike-gray">
            Try adjusting your filters or check back later for new deals.
          </p>
        </div>
      )}
    </Layout>
  )
}

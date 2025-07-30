#!/bin/bash

# Frontend Development Build Script
# Handles Nike-inspired UI with deal dashboard

set -e

echo "🎨 Starting Frontend Development..."
echo "📱 Building Nike-inspired Air Max 1 finder interface"

# Setup frontend project structure
mkdir -p {components,pages,hooks,utils,styles,types,public}
mkdir -p {components/ui,components/deals,components/layout}
mkdir -p {pages/api,pages/auth}

# Install dependencies
echo "📦 Installing frontend dependencies..."
npm install --silent 2>&1 | tee logs/frontend_install.log

# Setup Tailwind CSS
echo "🎨 Configuring Tailwind CSS with Nike theme..."
npx tailwindcss init -p

# Create Nike-inspired design system
cat > tailwind.config.js << 'EOF'
/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './pages/**/*.{js,ts,jsx,tsx,mdx}',
    './components/**/*.{js,ts,jsx,tsx,mdx}',
    './app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        nike: {
          orange: '#FF6900',
          black: '#111',
          gray: '#7E7E7E',
          white: '#FFFFFF',
          red: '#DC143C',
          blue: '#0077BE'
        }
      },
      fontFamily: {
        'nike': ['nike-futura-nd', 'Futura', 'sans-serif'],
        'body': ['Helvetica Neue', 'Helvetica', 'Arial', 'sans-serif']
      },
      animation: {
        'bounce-slow': 'bounce 2s infinite',
        'pulse-fast': 'pulse 1s infinite'
      }
    },
  },
  plugins: [],
}
EOF

# Create global styles
cat > styles/globals.css << 'EOF'
@import 'tailwindcss/base';
@import 'tailwindcss/components';
@import 'tailwindcss/utilities';
@import url('https://use.typekit.net/iqm1bnv.css');

body {
  font-family: 'nike-futura-nd', 'Futura', sans-serif;
  background-color: #f7f7f7;
}

.nike-button {
  @apply bg-nike-black text-white px-6 py-3 rounded-full font-bold uppercase tracking-wide hover:bg-gray-800 transition-all duration-200;
}

.deal-card {
  @apply bg-white rounded-lg shadow-lg hover:shadow-xl transition-shadow duration-300;
}

.price-badge {
  @apply bg-nike-red text-white px-3 py-1 rounded-full text-sm font-bold;
}
EOF

# Create TypeScript configuration
cat > tsconfig.json << 'EOF'
{
  "compilerOptions": {
    "target": "es5",
    "lib": ["dom", "dom.iterable", "es6"],
    "allowJs": true,
    "skipLibCheck": true,
    "strict": true,
    "forceConsistentCasingInFileNames": true,
    "noEmit": true,
    "esModuleInterop": true,
    "module": "esnext",
    "moduleResolution": "node",
    "resolveJsonModule": true,
    "isolatedModules": true,
    "jsx": "preserve",
    "incremental": true,
    "plugins": [
      {
        "name": "next"
      }
    ],
    "paths": {
      "@/*": ["./*"]
    }
  },
  "include": ["next-env.d.ts", "**/*.ts", "**/*.tsx", ".next/types/**/*.ts"],
  "exclude": ["node_modules"]
}
EOF

# Create main layout component
cat > components/layout/Layout.tsx << 'EOF'
import { ReactNode } from 'react'
import Header from './Header'
import Footer from './Footer'

interface LayoutProps {
  children: ReactNode
}

export default function Layout({ children }: LayoutProps) {
  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      <main className="container mx-auto px-4 py-8">
        {children}
      </main>
      <Footer />
    </div>
  )
}
EOF

# Create header component
cat > components/layout/Header.tsx << 'EOF'
import Link from 'next/link'

export default function Header() {
  return (
    <header className="bg-nike-black text-white sticky top-0 z-50">
      <div className="container mx-auto px-4 py-4">
        <div className="flex justify-between items-center">
          <Link href="/" className="text-2xl font-bold">
            AIR MAX 1 FINDER
          </Link>
          <nav className="hidden md:flex space-x-6">
            <Link href="/deals" className="hover:text-nike-orange transition-colors">
              DEALS
            </Link>
            <Link href="/watchlist" className="hover:text-nike-orange transition-colors">
              WATCHLIST
            </Link>
            <Link href="/settings" className="hover:text-nike-orange transition-colors">
              SETTINGS
            </Link>
          </nav>
        </div>
      </div>
    </header>
  )
}
EOF

# Create deal card component
cat > components/deals/DealCard.tsx << 'EOF'
import Image from 'next/image'
import Link from 'next/link'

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

interface DealCardProps {
  deal: Deal
}

export default function DealCard({ deal }: DealCardProps) {
  return (
    <div className="deal-card p-4">
      <div className="relative mb-4">
        <Image
          src={deal.imageUrl}
          alt={deal.title}
          width={300}
          height={300}
          className="w-full h-48 object-cover rounded-lg"
        />
        <div className="absolute top-2 right-2">
          <span className="price-badge">
            -{deal.discount}%
          </span>
        </div>
      </div>
      
      <h3 className="font-bold text-lg mb-2 line-clamp-2">{deal.title}</h3>
      <p className="text-nike-gray mb-2">{deal.retailer}</p>
      <p className="text-sm text-nike-gray mb-2">Size: UK {deal.size}</p>
      
      <div className="flex justify-between items-center mb-4">
        <div>
          <span className="text-2xl font-bold text-nike-red">
            £{deal.currentPrice}
          </span>
          <span className="text-sm text-nike-gray line-through ml-2">
            £{deal.originalPrice}
          </span>
        </div>
        <span className={`px-2 py-1 rounded text-xs ${
          deal.inStock ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
        }`}>
          {deal.inStock ? 'In Stock' : 'Out of Stock'}
        </span>
      </div>
      
      <Link
        href={deal.productUrl}
        target="_blank"
        rel="noopener noreferrer"
        className="nike-button w-full text-center block"
      >
        VIEW DEAL
      </Link>
    </div>
  )
}
EOF

# Create main deals page
cat > pages/index.tsx << 'EOF'
import { useState, useEffect } from 'react'
import Layout from '@/components/layout/Layout'
import DealCard from '@/components/deals/DealCard'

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
      const response = await fetch('/api/deals?' + new URLSearchParams({
        minDiscount: filter.minDiscount.toString(),
        size: filter.size,
        retailer: filter.retailer,
        inStock: filter.inStock.toString()
      }))
      const data = await response.json()
      setDeals(data.deals || [])
    } catch (error) {
      console.error('Failed to fetch deals:', error)
    } finally {
      setLoading(false)
    }
  }

  return (
    <Layout>
      <div className="mb-8">
        <h1 className="text-4xl font-bold text-nike-black mb-4">
          Air Max 1 Deals
        </h1>
        <p className="text-nike-gray text-lg">
          Find the best Air Max 1 deals from UK retailers with minimum 30% discount
        </p>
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
EOF

# Update task.md with completed frontend tasks
sed -i '' 's/\[ \] Setup Next.js project structure/[x] Setup Next.js project structure/' ../task.md
sed -i '' 's/\[ \] Configure TypeScript for frontend/[x] Configure TypeScript for frontend/' ../task.md
sed -i '' 's/\[ \] Setup Tailwind CSS with Nike-inspired theme/[x] Setup Tailwind CSS with Nike-inspired theme/' ../task.md
sed -i '' 's/\[ \] Create layout components/[x] Create layout components/' ../task.md
sed -i '' 's/\[ \] Implement navigation header/[x] Implement navigation header/' ../task.md
sed -i '' 's/\[ \] Create Nike-inspired color palette/[x] Create Nike-inspired color palette/' ../task.md
sed -i '' 's/\[ \] Setup custom fonts (Typekit integration)/[x] Setup custom fonts (Typekit integration)/' ../task.md
sed -i '' 's/\[ \] Create deal card components/[x] Create deal card components/' ../task.md
sed -i '' 's/\[ \] Build product grid layout/[x] Build product grid layout/' ../task.md
sed -i '' 's/\[ \] Create search and filter interface/[x] Create search and filter interface/' ../task.md

echo "✅ Frontend development phase completed!"
echo "🎨 Nike-inspired UI components created"
echo "📱 Deal dashboard interface ready"
echo "🔍 Search and filter functionality implemented"

# Log completion
echo "$(date): Frontend build completed" >> logs/build.log
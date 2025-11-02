import Link from 'next/link'
import Image from 'next/image'
import { useState, useEffect } from 'react'
import { authAPI } from '../../lib/api'

export default function Header() {
  const [isAuthenticated, setIsAuthenticated] = useState(false)

  useEffect(() => {
    setIsAuthenticated(authAPI.isAuthenticated())
  }, [])

  const handleLogout = () => {
    authAPI.logout()
  }

  return (
    <header className="bg-nike-black text-white sticky top-0 z-50">
      <div className="container mx-auto px-4 py-4">
        <div className="flex justify-between items-center">
          <Link href="/" className="flex items-center space-x-3">
            <Image
              src="/logo/SVG/MF-Logo-White.svg"
              alt="MaxFinder Logo"
              width={40}
              height={40}
              className="w-10 h-10"
            />
            <div className="flex flex-col">
              <span className="text-lg font-bold tracking-wide">MAXFINDER</span>
              <span className="text-xs text-nike-orange font-medium">AIR MAX 1 DEALS</span>
            </div>
          </Link>

          <nav className="hidden md:flex space-x-6 items-center">
            <Link href="/" className="hover:text-nike-orange transition-colors font-medium">
              DEALS
            </Link>

            {isAuthenticated ? (
              <>
                <Link href="/watchlist" className="hover:text-nike-orange transition-colors font-medium">
                  WATCHLIST
                </Link>
                <Link href="/settings" className="hover:text-nike-orange transition-colors font-medium">
                  SETTINGS
                </Link>
                <button
                  onClick={handleLogout}
                  className="bg-nike-orange px-4 py-2 rounded hover:bg-opacity-90 transition-all font-bold"
                >
                  LOGOUT
                </button>
              </>
            ) : (
              <>
                <Link
                  href="/login"
                  className="hover:text-nike-orange transition-colors font-medium"
                >
                  LOGIN
                </Link>
                <Link
                  href="/register"
                  className="bg-nike-orange px-4 py-2 rounded hover:bg-opacity-90 transition-all font-bold"
                >
                  REGISTER
                </Link>
              </>
            )}
          </nav>
        </div>
      </div>
    </header>
  )
}

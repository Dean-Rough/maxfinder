import Link from 'next/link'
import Image from 'next/image'

export default function Header() {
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

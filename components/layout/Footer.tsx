import Link from 'next/link'
import Image from 'next/image'

export default function Footer() {
  return (
    <footer className="bg-nike-black text-white py-12">
      <div className="container mx-auto px-4">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
          {/* Brand Section */}
          <div className="col-span-1 md:col-span-2">
            <Link href="/" className="flex items-center space-x-3 mb-4">
              <Image 
                src="/logo/SVG/MF-Logo-White.svg" 
                alt="MaxFinder Logo" 
                width={32} 
                height={32}
                className="w-8 h-8"
              />
              <div className="flex flex-col">
                <span className="text-lg font-bold tracking-wide">MAXFINDER</span>
                <span className="text-xs text-nike-orange font-medium">AIR MAX 1 DEALS</span>
              </div>
            </Link>
            <p className="text-nike-gray text-sm max-w-md">
              Your personal Air Max 1 deal finder. We scan 50+ UK retailers daily to find you the best deals with minimum 30% discounts.
            </p>
            <div className="mt-4 flex space-x-4 text-sm text-nike-gray">
              <span>🔍 50+ Retailers</span>
              <span>💰 30%+ Discounts</span>
              <span>📧 Daily Alerts</span>
            </div>
          </div>

          {/* Quick Links */}
          <div>
            <h3 className="text-white font-bold text-sm uppercase tracking-wide mb-4">
              Quick Links
            </h3>
            <ul className="space-y-2 text-sm">
              <li>
                <Link href="/deals" className="text-nike-gray hover:text-nike-orange transition-colors">
                  All Deals
                </Link>
              </li>
              <li>
                <Link href="/watchlist" className="text-nike-gray hover:text-nike-orange transition-colors">
                  Watchlist
                </Link>
              </li>
              <li>
                <Link href="/settings" className="text-nike-gray hover:text-nike-orange transition-colors">
                  Settings
                </Link>
              </li>
              <li>
                <Link href="/notifications" className="text-nike-gray hover:text-nike-orange transition-colors">
                  Notifications
                </Link>
              </li>
            </ul>
          </div>

          {/* Support */}
          <div>
            <h3 className="text-white font-bold text-sm uppercase tracking-wide mb-4">
              Support
            </h3>
            <ul className="space-y-2 text-sm">
              <li>
                <Link href="/help" className="text-nike-gray hover:text-nike-orange transition-colors">
                  Help Center
                </Link>
              </li>
              <li>
                <Link href="/contact" className="text-nike-gray hover:text-nike-orange transition-colors">
                  Contact Us
                </Link>
              </li>
              <li>
                <Link href="/privacy" className="text-nike-gray hover:text-nike-orange transition-colors">
                  Privacy Policy
                </Link>
              </li>
              <li>
                <Link href="/terms" className="text-nike-gray hover:text-nike-orange transition-colors">
                  Terms of Service
                </Link>
              </li>
            </ul>
          </div>
        </div>

        {/* Bottom Bar */}
        <div className="border-t border-gray-800 mt-8 pt-8 flex flex-col md:flex-row justify-between items-center">
          <div className="text-nike-gray text-sm">
            © 2025 MaxFinder. All rights reserved. Made for Air Max 1 enthusiasts.
          </div>
          <div className="text-nike-gray text-sm mt-4 md:mt-0">
            <span>Powered by ❤️ and Nike inspiration</span>
          </div>
        </div>
      </div>
    </footer>
  )
}
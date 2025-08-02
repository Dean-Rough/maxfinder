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

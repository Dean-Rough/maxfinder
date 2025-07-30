# 👟 Air Max 1 Finder

**Personal Air Max 1 deal finder for UK retailers with minimum 30% discounts**

A comprehensive web scraping application that monitors 50+ UK retailers for Air Max 1 deals in sizes UK 8-9, featuring Nike-inspired design and daily notifications.

## 🚀 One-Shot Build System

This project features a revolutionary **tmux-based one-shot build system** that can build the entire application from scratch in **16-18 hours** with full automation.

### Quick Start

```bash
# Clone and setup
git clone <repository-url>
cd MaxFinder

# Run one-shot build (creates tmux sessions)
npm run setup

# Monitor progress
./build_status.sh

# Or attach to build session
tmux attach-session -t maxfinder-build
```

## 🏗️ Architecture

### Core Components

- **Frontend**: Next.js + TypeScript with Nike-inspired design
- **Backend**: FastAPI with JWT authentication  
- **Database**: PostgreSQL + Redis caching
- **Scrapers**: 50+ UK retailer scrapers with robust error handling
- **Notifications**: Email + push notifications with personalized preferences
- **Monitoring**: Real-time progress tracking and health monitoring

### UK Retailers Covered (50+ sites)

#### Tier 1 - Major Chains
- Size?, JD Sports, Footlocker, Office, Schuh, ASOS

#### Tier 2 - Premium/Department  
- End Clothing, Selfridges, Harvey Nichols, John Lewis, House of Fraser, Very, Zalando UK, Urban Outfitters

#### Tier 3 - Sneaker Specialists
- Offspring, Hanon Shop, Wellgosh, Crooked Tongues, Size? Previews, Good as Gold, Aphrodite1994, Supereight Studio, Pro:Direct, Footasylum, Naked CPH UK, Courir UK

#### Tier 4 - Streetwear/Independent
- Article, Hipstore, Present London, Machine-A, Goodhood, Choice Store, Palace, Stuarts London, Tower London, Livestock UK

#### Tier 5 - Regional/Boutiques
- Cricket Liverpool, Tessuti, USC, Bank Fashion, Scotts Menswear, Flannels, Panache, Natterjacks

#### Tier 6 - Discount/Outlet
- TK Maxx, Sports Direct, Allsole, Get The Label, MandM Direct, Express Trainers

## 🛠️ Development Setup

### Prerequisites
- Node.js 18+
- Python 3.9+
- PostgreSQL 13+
- Redis 6+
- Chrome (for Selenium)

### Local Development

```bash
# Install dependencies
npm install
pip install -r backend/requirements.txt

# Setup database
docker-compose up -d postgres redis
python database/migrate.py
python database/seed_retailers.py

# Start development servers
npm run dev          # Frontend (port 3000)
uvicorn backend.main:app --reload  # Backend (port 8000)

# Run scrapers
python scrapers/tier1_coordinator.py
python scrapers/tier2_coordinator.py

# Send notifications
python notifications/daily_check.py
```

## 🎯 Features

### Deal Discovery
- **Weekly scraping** of 50+ UK retailers
- **Minimum 30% discount** threshold
- **Size filtering** for UK 8-9 (EU 42-43)
- **Real-time price tracking** with historical data
- **Stock monitoring** and availability alerts

### Notifications
- **Daily email notifications** with Nike-inspired templates
- **Push notifications** for immediate price alerts
- **Personalized preferences** for sizes and discount thresholds
- **Unsubscribe management** and preference updates

### User Experience
- **Nike-inspired design** with Typekit fonts
- **Responsive interface** optimized for mobile and desktop
- **Advanced filtering** by retailer, size, discount, and stock
- **Price history charts** and trend analysis
- **Watchlist functionality** for specific models

## 📊 Build System

### Tmux Architecture
The one-shot build system uses **6 parallel tmux sessions**:

1. **Frontend**: React/Next.js development with Nike design system
2. **Backend**: FastAPI server with authentication and APIs  
3. **Database**: PostgreSQL setup with 50+ retailer seeding
4. **Scrapers T1**: Major retailers (Size?, JD Sports, Footlocker, etc.)
5. **Scrapers T2**: Boutiques and outlets (Palace, TK Maxx, etc.)
6. **Notifications**: Email/push system with templates
7. **Monitor**: Real-time progress tracking

### Task Management
- **322 granular tasks** tracked in `task.md`
- **Real-time progress monitoring** with completion percentages
- **Automated error detection** and recovery
- **Performance metrics** and build time estimation

### Build Phases
1. **Hours 1-2**: Infrastructure & Database (50 tasks)
2. **Hours 3-6**: Core Scrapers Tier 1-2 (42 tasks)  
3. **Hours 7-10**: Frontend & API Development (90 tasks)
4. **Hours 11-14**: Remaining Scrapers Tier 3-6 (108 tasks)
5. **Hours 15-16**: Notifications & Monitoring (40 tasks)
6. **Hours 17-18**: Integration & Testing (remaining tasks)

## 🔧 Configuration

### Environment Variables

```bash
# Database
DATABASE_URL=postgresql://user:pass@localhost/airmax1finder
REDIS_URL=redis://localhost:6379

# Authentication  
SECRET_KEY=your-secret-key
JWT_ALGORITHM=HS256

# Email Notifications
SMTP_SERVER=smtp.gmail.com
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
FROM_EMAIL=noreply@airmax1finder.com

# Push Notifications
FCM_SERVER_KEY=your-fcm-server-key

# Scraping
SCRAPER_DELAY=2
MAX_CONCURRENT_SCRAPERS=5
PROXY_LIST=optional-proxy-list
```

### User Preferences

Users can customize:
- **Minimum discount threshold** (30-90%)
- **Preferred sizes** (UK 8, 8.5, 9)
- **Notification frequency** (daily, instant, weekly)
- **Retailer preferences** (include/exclude specific stores)
- **Price alerts** for watchlist items

## 📈 Monitoring

### Real-Time Dashboards
- **Task progress** with completion percentages
- **Scraper health** and success rates  
- **Deal discovery** metrics and trends
- **Notification delivery** statistics
- **System performance** and resource usage

### Logging
- **Structured logging** with different levels
- **Error tracking** with Sentry integration
- **Performance metrics** with Prometheus
- **Build logs** in `logs/` directory

## 🚀 Deployment

### Production Setup

```bash
# Build for production
npm run build
docker build -t airmax1finder .

# Deploy with Docker Compose
docker-compose -f docker-compose.prod.yml up -d

# Setup scheduled scraping
crontab -e
# Add: 0 6 * * * /path/to/scraper_cron.sh
```

### Scaling Considerations
- **Database read replicas** for high-traffic scenarios
- **Redis clustering** for caching at scale
- **Load balancing** for multiple backend instances
- **CDN integration** for static assets and images
- **Queue system** (Celery/RQ) for background scraping jobs

## 📚 API Documentation

### Authentication Endpoints
- `POST /api/v1/auth/register` - User registration
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/refresh` - Token refresh

### Deal Endpoints  
- `GET /api/v1/deals` - List deals with filtering
- `GET /api/v1/deals/{id}` - Get specific deal
- `GET /api/v1/deals/stats` - Deal statistics

### User Endpoints
- `GET /api/v1/users/profile` - User profile
- `PUT /api/v1/users/preferences` - Update preferences
- `POST /api/v1/users/watchlist` - Add to watchlist

## 🧪 Testing

```bash
# Run frontend tests
npm test

# Run backend tests  
pytest backend/tests/

# Run scraper tests
python -m pytest scrapers/tests/

# Run integration tests
npm run test:e2e
```

## 📄 License

MIT License - See [LICENSE](LICENSE) file for details.

## 🤝 Contributing

This is a personal project, but feel free to:
- Report bugs and issues
- Suggest new UK retailers to add
- Propose feature improvements
- Submit pull requests

## 🙏 Acknowledgments

- **Nike** for design inspiration
- **UK sneaker retailers** for providing deals
- **Open source community** for excellent tools and libraries

---

**Built with ❤️ for Air Max 1 enthusiasts**

*Find the best deals, save money, and never miss a drop.*
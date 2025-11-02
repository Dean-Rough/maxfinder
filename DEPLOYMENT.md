# 🚀 Deploying MaxFinder to Vercel

This guide will help you deploy MaxFinder to Vercel for testing.

## 📋 Prerequisites

1. [Vercel Account](https://vercel.com/signup) (free tier works)
2. [Vercel CLI](https://vercel.com/cli) installed: `npm i -g vercel`
3. Cloud PostgreSQL database (we'll use Neon - free tier)

---

## 🗄️ Step 1: Setup Cloud Database (Neon)

### Option A: Neon (Recommended - Free & Fast)

1. Go to [Neon](https://neon.tech) and sign up
2. Create a new project called "maxfinder"
3. Copy the connection string (looks like: `postgresql://user:pass@host/database`)
4. Save it for later - we'll use it in Vercel

### Option B: Supabase (Alternative)

1. Go to [Supabase](https://supabase.com) and create account
2. Create new project
3. Go to Settings > Database > Connection String
4. Copy the "Connection pooling" string
5. Save for later

### Option C: Railway (Alternative)

1. Go to [Railway](https://railway.app) and sign up
2. Create new project > Add PostgreSQL
3. Copy the `DATABASE_URL` from variables
4. Save for later

---

## 🚀 Step 2: Deploy to Vercel

### Method 1: Vercel CLI (Recommended)

```bash
# Login to Vercel
vercel login

# Deploy from project root
cd /path/to/maxfinder
vercel
```

Follow the prompts:
- Set up and deploy? **Yes**
- Which scope? **Select your account**
- Link to existing project? **No**
- Project name? **maxfinder** (or your choice)
- Directory? **.** (current directory)
- Override settings? **No**

### Method 2: Vercel Dashboard

1. Go to [Vercel Dashboard](https://vercel.com/dashboard)
2. Click "Add New..." → "Project"
3. Import your Git repository
4. Configure:
   - **Framework Preset**: Next.js
   - **Root Directory**: ./
   - **Build Command**: `npm run build`
   - **Output Directory**: `.next`

---

## 🔐 Step 3: Configure Environment Variables

In Vercel Dashboard → Your Project → Settings → Environment Variables, add:

### Required Variables:

| Variable | Value | Example |
|----------|-------|---------|
| `NEXT_PUBLIC_API_URL` | `/api` | `/api` (for production) |
| `DATABASE_URL` | Your Neon/Supabase URL | `postgresql://user:pass@host/db` |
| `JWT_SECRET_KEY` | Random 32+ char string | `your-super-secret-key-here` |

### Optional Variables:

| Variable | Value | Notes |
|----------|-------|-------|
| `REDIS_URL` | Redis connection string | Optional - for caching |

### How to Add:

1. Go to Vercel Dashboard → Your Project
2. Click **Settings** → **Environment Variables**
3. Add each variable:
   - Name: `DATABASE_URL`
   - Value: `postgresql://user:pass@host/db`
   - Environment: **Production, Preview, Development**
4. Click **Save**

---

## 🗄️ Step 4: Initialize Database

After deployment, you need to create tables and seed data.

### Option A: Use Vercel CLI

```bash
# Connect to your deployed function
vercel env pull .env.local

# Run database initialization locally against cloud DB
python -c "from backend.database.connection import init_db; init_db()"
python database/seed_sample_data.py
```

### Option B: Direct SQL (Neon/Supabase Dashboard)

1. Go to your database dashboard (Neon/Supabase)
2. Open SQL Editor
3. Run this to create tables:

```sql
-- Create retailers table
CREATE TABLE IF NOT EXISTS retailers (
    id SERIAL PRIMARY KEY,
    name VARCHAR UNIQUE NOT NULL,
    domain VARCHAR UNIQUE NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    last_scraped TIMESTAMP,
    scraper_class VARCHAR,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create products table
CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    title VARCHAR NOT NULL,
    brand VARCHAR DEFAULT 'Nike',
    model VARCHAR DEFAULT 'Air Max 1',
    sku VARCHAR,
    gender VARCHAR,
    image_url TEXT,
    product_url TEXT,
    retailer_id INTEGER REFERENCES retailers(id),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create prices table
CREATE TABLE IF NOT EXISTS prices (
    id SERIAL PRIMARY KEY,
    product_id INTEGER REFERENCES products(id),
    size_uk FLOAT,
    size_eu FLOAT,
    current_price FLOAT,
    original_price FLOAT,
    currency VARCHAR DEFAULT 'GBP',
    in_stock BOOLEAN DEFAULT TRUE,
    stock_level VARCHAR,
    scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create deals table
CREATE TABLE IF NOT EXISTS deals (
    id SERIAL PRIMARY KEY,
    product_id INTEGER REFERENCES products(id),
    size_uk FLOAT,
    discount_percentage FLOAT,
    original_price FLOAT,
    deal_price FLOAT,
    savings_amount FLOAT,
    is_active BOOLEAN DEFAULT TRUE,
    deal_start TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    deal_end TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create users table
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR UNIQUE NOT NULL,
    hashed_password VARCHAR NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    preferred_sizes VARCHAR,
    min_discount INTEGER DEFAULT 30,
    email_notifications BOOLEAN DEFAULT TRUE,
    push_notifications BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP
);

-- Create watchlist table
CREATE TABLE IF NOT EXISTS watchlist (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    product_id INTEGER REFERENCES products(id),
    target_price FLOAT,
    size_uk FLOAT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

4. Then insert sample data (use the seed script or manually insert)

---

## 📝 Step 5: Verify Deployment

### Test Your Deployment:

1. **Frontend**: `https://your-project.vercel.app`
2. **API Health**: `https://your-project.vercel.app/api/health`
3. **API Docs**: `https://your-project.vercel.app/api/docs`

### Quick Tests:

```bash
# Test API health
curl https://your-project.vercel.app/api/health

# Test deals endpoint
curl https://your-project.vercel.app/api/api/v1/deals

# Open in browser
open https://your-project.vercel.app
```

---

## 🐛 Troubleshooting

### Issue: "Database connection failed"

**Solution**: Check DATABASE_URL environment variable
```bash
# Verify in Vercel Dashboard → Settings → Environment Variables
# Make sure it's set for Production, Preview, and Development
```

### Issue: "Module not found" errors

**Solution**: Ensure requirements.txt is at root level
```bash
# We created this file - it should be in /maxfinder/requirements.txt
# Vercel will automatically detect and install Python dependencies
```

### Issue: "API returns 404"

**Solution**: Check vercel.json routing configuration
```json
{
  "routes": [
    {
      "src": "/api/(.*)",
      "dest": "backend/main.py"
    }
  ]
}
```

### Issue: "CORS errors"

**Solution**: Update CORS settings in backend/main.py
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "https://your-project.vercel.app"  # Add your Vercel domain
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)
```

---

## 🎯 Quick Deploy Checklist

- [ ] Create Neon/Supabase database
- [ ] Copy DATABASE_URL
- [ ] Generate JWT_SECRET_KEY (32+ chars)
- [ ] Deploy to Vercel via CLI or Dashboard
- [ ] Add environment variables in Vercel
- [ ] Initialize database tables (SQL or script)
- [ ] Seed sample data
- [ ] Test frontend: `https://your-project.vercel.app`
- [ ] Test API: `https://your-project.vercel.app/api/health`
- [ ] Register test user and verify functionality

---

## 🔄 Redeploying Updates

After making changes locally:

```bash
# Commit changes
git add .
git commit -m "Your update message"
git push

# Vercel will automatically redeploy on push
# Or manually trigger:
vercel --prod
```

---

## 💡 Pro Tips

1. **Environment-specific configs**: Use different DATABASE_URL for preview vs production
2. **Secrets**: Never commit .env files - use Vercel environment variables
3. **Logs**: Check Vercel Functions logs for backend errors
4. **Performance**: Neon has connection pooling - use it for better performance

---

## 📚 Resources

- [Vercel Documentation](https://vercel.com/docs)
- [Neon Documentation](https://neon.tech/docs)
- [FastAPI on Vercel](https://vercel.com/guides/using-fastapi-with-vercel)
- [Next.js Environment Variables](https://nextjs.org/docs/basic-features/environment-variables)

---

## ✅ Success!

Once deployed, you'll have:
- ✅ Live frontend at `https://your-project.vercel.app`
- ✅ Serverless backend API
- ✅ Cloud PostgreSQL database
- ✅ Automatic deployments on git push
- ✅ Free SSL certificate
- ✅ Global CDN

**Your MaxFinder app is now live! 🎉**

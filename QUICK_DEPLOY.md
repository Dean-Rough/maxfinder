# ⚡ Quick Deploy to Vercel (5 Minutes)

## 🎯 TL;DR - Deploy Now!

```bash
# 1. Install Vercel CLI
npm i -g vercel

# 2. Login
vercel login

# 3. Deploy!
vercel

# 4. Follow prompts and you're live! 🚀
```

---

## 📋 Step-by-Step (First Time)

### **1. Setup Database (2 minutes)**

Go to [Neon.tech](https://neon.tech) → Sign up → Create project "maxfinder"

Copy your connection string - it looks like:
```
postgresql://user:password@ep-xxx.region.aws.neon.tech/neondb
```

### **2. Deploy to Vercel (1 minute)**

```bash
# From your maxfinder directory
cd /path/to/maxfinder

# Deploy
vercel

# Answer prompts:
# - Set up and deploy? Yes
# - Scope? [Your account]
# - Link to existing? No
# - Project name? maxfinder
# - Directory? ./
# - Override settings? No
```

### **3. Add Environment Variables (1 minute)**

In your browser, Vercel will open to your project dashboard.

Go to: **Settings** → **Environment Variables**

Add these 2 required variables:

| Name | Value |
|------|-------|
| `DATABASE_URL` | Your Neon connection string |
| `JWT_SECRET_KEY` | Any random 32+ character string |

Click **Save** for each.

### **4. Redeploy (30 seconds)**

```bash
vercel --prod
```

### **5. Initialize Database (1 minute)**

```bash
# Set environment variable temporarily
export DATABASE_URL="your-neon-connection-string"

# Initialize tables
python -c "from backend.database.connection import init_db; init_db()"

# Seed sample data
python database/seed_sample_data.py
```

---

## ✅ You're Live!

Your app is now running at: `https://your-project.vercel.app`

### Test it:
- Frontend: `https://your-project.vercel.app`
- API Health: `https://your-project.vercel.app/api/health`
- API Docs: `https://your-project.vercel.app/api/docs`

---

## 🎉 What You Get

✅ **Live URL** - Share with anyone
✅ **Auto SSL** - Secure HTTPS
✅ **Global CDN** - Fast worldwide
✅ **Auto deploys** - On every git push
✅ **Free hosting** - Vercel free tier
✅ **Serverless** - Scales automatically

---

## 🔄 Making Updates

```bash
# Make your changes locally
git add .
git commit -m "Update"
git push

# Vercel auto-deploys on push!
# Or manually: vercel --prod
```

---

## 🆘 Troubleshooting

### Can't connect to database?
- Check DATABASE_URL in Vercel environment variables
- Make sure it's set for all environments (Production, Preview, Development)

### API returns 404?
- Wait 1-2 minutes after deployment for serverless functions to activate
- Check `https://your-project.vercel.app/api/health`

### CORS errors?
- The app auto-detects Vercel domains
- No manual configuration needed!

---

## 💡 Pro Tips

1. **Custom Domain**: Settings → Domains → Add your domain
2. **Preview Deploys**: Every branch gets a preview URL
3. **Logs**: Runtime → View logs to debug issues
4. **Analytics**: Built-in analytics on free tier

---

**That's it! You're deployed! 🚀**

For detailed info, see `DEPLOYMENT.md`

# 🎨 Setting Up MaxFinder with Cursor IDE

## What is Cursor?

Cursor is an AI-powered code editor built on VS Code. It's perfect for this project because it helps with code understanding, refactoring, and development.

**Website:** [cursor.sh](https://cursor.sh)

---

## 📥 Installing Cursor

### Windows

1. Go to [cursor.sh](https://cursor.sh)
2. Click **"Download for Windows"**
3. Run the downloaded installer (`CursorSetup.exe`)
4. Follow the installation wizard
5. Launch Cursor

### macOS

1. Go to [cursor.sh](https://cursor.sh)
2. Click **"Download for Mac"**
3. Open the downloaded `.dmg` file
4. Drag Cursor to your Applications folder
5. Launch Cursor from Applications

### Linux

```bash
# Download the AppImage
wget https://download.cursor.sh/linux/appImage/x64

# Make it executable
chmod +x cursor-*.AppImage

# Run Cursor
./cursor-*.AppImage
```

Or use the `.deb` package:
```bash
# Download .deb
wget https://download.cursor.sh/linux/deb/x64

# Install
sudo dpkg -i cursor-*.deb
```

---

## 🚀 Setting Up MaxFinder in Cursor

### Step 1: Clone the Repository

**Option A: Using Cursor's Built-in Git**

1. Open Cursor
2. Press `Ctrl+Shift+P` (Windows/Linux) or `Cmd+Shift+P` (Mac)
3. Type: `Git: Clone`
4. Enter repository URL: `https://github.com/Dean-Rough/maxfinder.git`
5. Choose a folder location
6. Click "Open" when prompted

**Option B: Using Terminal**

```bash
# Clone the repository
git clone https://github.com/Dean-Rough/maxfinder.git

# Navigate to the folder
cd maxfinder

# Open in Cursor
cursor .
```

### Step 2: Switch to Development Branch

```bash
# Check out the latest development branch
git checkout claude/app-overhaul-analysis-011CUioiuTWgJTtVH2i8immn
```

Or use Cursor's UI:
1. Click the branch name in bottom-left corner
2. Select: `claude/app-overhaul-analysis-011CUioiuTWgJTtVH2i8immn`

### Step 3: Install Dependencies

**Frontend:**
```bash
npm install
```

**Backend:**
```bash
pip install -r backend/requirements.txt
```

---

## 🎯 Cursor Setup for MaxFinder

### 1. Install Recommended Extensions

Press `Ctrl+Shift+X` and install:

- **Python** - Python language support
- **Pylance** - Python type checking
- **ESLint** - JavaScript/TypeScript linting
- **Tailwind CSS IntelliSense** - Tailwind autocomplete
- **Prisma** (optional) - Database schema support

### 2. Configure Python Interpreter

1. Press `Ctrl+Shift+P`
2. Type: `Python: Select Interpreter`
3. Choose your Python 3.9+ installation

### 3. Configure Cursor Settings

**File → Preferences → Settings** (or `Ctrl+,`)

Recommended settings:
```json
{
  "editor.formatOnSave": true,
  "editor.codeActionsOnSave": {
    "source.fixAll.eslint": true
  },
  "python.linting.enabled": true,
  "python.linting.pylintEnabled": true,
  "typescript.updateImportsOnFileMove.enabled": "always",
  "javascript.updateImportsOnFileMove.enabled": "always"
}
```

### 4. Setup Workspace

Create `.vscode/settings.json` in project root:
```json
{
  "files.exclude": {
    "**/__pycache__": true,
    "**/*.pyc": true,
    "**/node_modules": true,
    "**/.next": true
  },
  "python.defaultInterpreterPath": "${workspaceFolder}/venv/bin/python",
  "editor.formatOnSave": true
}
```

---

## 🔧 Cursor-Specific Features for MaxFinder

### 1. AI Chat (Ctrl+L)

Ask Cursor about the codebase:
- "Explain how the authentication works"
- "How do I add a new API endpoint?"
- "What does the DealService class do?"

### 2. AI Editing (Ctrl+K)

Select code and press `Ctrl+K` to:
- Refactor functions
- Add comments
- Fix bugs
- Optimize code

### 3. Codebase Chat (Ctrl+Shift+L)

Ask questions about the entire codebase:
- "Where is user authentication handled?"
- "Show me all API endpoints"
- "How does the database connection work?"

### 4. Terminal in Cursor

Press `` Ctrl+` `` to open integrated terminal:
```bash
# Run backend
uvicorn backend.main:app --reload

# Run frontend (in new terminal)
npm run dev
```

---

## 📁 Project Structure in Cursor

Once opened, you'll see:

```
maxfinder/
├── 📂 backend/              # FastAPI backend
│   ├── api/v1/             # API routes
│   ├── services/           # Business logic (DealService, AuthService)
│   ├── models/             # Database models
│   └── database/           # DB connection & config
├── 📂 pages/               # Next.js pages (React)
│   ├── index.tsx           # Homepage with deals
│   ├── login.tsx           # Login page
│   ├── register.tsx        # Registration
│   ├── watchlist.tsx       # Watchlist
│   └── settings.tsx        # User settings
├── 📂 components/          # React components
├── 📂 lib/                 # Utilities
│   └── api.ts              # API client
├── 📂 database/            # Database scripts
│   └── seed_sample_data.py # Sample data seeder
├── 📄 OVERHAUL.md          # Complete documentation
├── 📄 DEPLOYMENT.md        # Deployment guide
└── 📄 QUICK_DEPLOY.md      # Quick deploy guide
```

---

## 🚀 Running the Project in Cursor

### Start Everything

**Terminal 1 - Backend:**
```bash
uvicorn backend.main:app --reload --port 8000
```

**Terminal 2 - Frontend:**
```bash
npm run dev
```

**Terminal 3 - Database (if using Docker):**
```bash
docker-compose up -d
```

### Multiple Terminals in Cursor

1. Press `` Ctrl+` `` to open terminal
2. Click the **+** icon to add more terminals
3. Click the dropdown to switch between them

---

## 🎨 Cursor Tips for MaxFinder Development

### 1. Quick Navigation

- **Go to File:** `Ctrl+P` → Type filename
- **Go to Symbol:** `Ctrl+Shift+O` → Find functions/classes
- **Search Everything:** `Ctrl+Shift+F` → Search across all files

### 2. Multi-Cursor Editing

- `Alt+Click` - Add cursor
- `Ctrl+Alt+↑/↓` - Add cursor above/below
- `Ctrl+D` - Select next occurrence

### 3. Git Integration

- **Source Control:** `Ctrl+Shift+G`
- **View Diff:** Click modified file in sidebar
- **Commit:** Stage changes → Type message → Click ✓
- **Push:** Click `...` → Push

### 4. Debugging

**Python (Backend):**
1. Set breakpoint (click left of line number)
2. Press `F5`
3. Choose "Python: FastAPI"

**JavaScript/TypeScript (Frontend):**
1. Set breakpoint
2. Press `F5`
3. Choose "Next.js: debug full stack"

---

## 🔍 Exploring the Overhauled Code

### Key Files to Review:

1. **`OVERHAUL.md`** - Start here! Complete transformation guide
2. **`backend/services/deal_service.py`** - See the ORM rewrite
3. **`lib/api.ts`** - New TypeScript API client
4. **`pages/login.tsx`** - Authentication UI
5. **`backend/database/connection.py`** - Proper DB setup

### Use Cursor Chat to Learn:

```
Ctrl+L → Ask:
- "Show me what changed in the app overhaul"
- "Explain the new authentication system"
- "How does the frontend connect to the backend?"
```

---

## ✅ Verification Checklist

After setup, verify everything works:

```bash
# ✅ Python dependencies installed
pip list | grep fastapi

# ✅ Node dependencies installed
npm list --depth=0

# ✅ Can access files
cat OVERHAUL.md

# ✅ Git is working
git status
git log --oneline -3

# ✅ Cursor recognizes Python
# (Should see Python version in bottom-right)
```

---

## 🆘 Troubleshooting

### Cursor Can't Find Python

1. `Ctrl+Shift+P` → `Python: Select Interpreter`
2. Choose Python 3.9+
3. If not listed, click "Enter interpreter path"
4. Navigate to your Python installation

### Extensions Not Working

1. `Ctrl+Shift+X` → Extensions
2. Click "Reload Required" if shown
3. Restart Cursor

### Git Not Working

1. Install Git: [git-scm.com](https://git-scm.com)
2. Restart Cursor
3. `Ctrl+Shift+P` → `Git: Clone`

### Terminal Not Opening

- Windows: `Ctrl+`` ` ``
- Mac: `Cmd+`` ` ``
- Or: View → Terminal

---

## 🎓 Learning Resources

### Cursor Docs
- [cursor.sh/docs](https://cursor.sh/docs)
- [YouTube tutorials](https://youtube.com/results?search_query=cursor+ide+tutorial)

### MaxFinder Docs
- **OVERHAUL.md** - App transformation guide
- **DEPLOYMENT.md** - How to deploy
- **QUICK_DEPLOY.md** - Fast deploy guide

---

## 💡 Pro Tips

1. **Use AI Chat liberally** - Ask Cursor to explain any code
2. **Split Editor** - `Ctrl+\` to view frontend and backend side-by-side
3. **Search History** - `Ctrl+Shift+P` → "Show Recent Files"
4. **Zen Mode** - `Ctrl+K Z` for distraction-free coding
5. **Command Palette** - `Ctrl+Shift+P` - Access everything

---

## 🎯 Next Steps After Setup

1. Read **OVERHAUL.md** to understand the transformation
2. Run the app locally:
   ```bash
   # Terminal 1: Backend
   uvicorn backend.main:app --reload

   # Terminal 2: Frontend
   npm run dev
   ```
3. Open http://localhost:3000 in browser
4. Explore the code using Cursor's AI features
5. Make your first change and commit it!

---

## ✨ Welcome to MaxFinder Development!

You now have:
- ✅ Cursor IDE installed and configured
- ✅ MaxFinder project cloned and ready
- ✅ All dependencies installed
- ✅ AI-powered development environment

**Happy coding! 🚀**

For questions about the app itself, see **OVERHAUL.md**

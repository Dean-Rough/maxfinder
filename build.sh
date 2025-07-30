#!/bin/bash

# Air Max 1 Finder - One-Shot Tmux Build System
# Builds complete app with all UK retailers in parallel

set -e

echo "🚀 Starting Air Max 1 Finder One-Shot Build..."
echo "📅 Build started at: $(date)"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Create logs directory
mkdir -p logs

# Kill existing tmux session if it exists
tmux kill-session -t maxfinder-build 2>/dev/null || true

echo -e "${BLUE}📋 Creating tmux sessions for parallel development...${NC}"

# Create main session with 6 windows
tmux new-session -d -s maxfinder-build -n "main" -c "$(pwd)"

# Window 1: Frontend Development
tmux new-window -t maxfinder-build -n "frontend" -c "$(pwd)"
tmux send-keys -t maxfinder-build:frontend "echo 'Frontend Development Starting...' && ./scripts/build_frontend.sh" Enter

# Window 2: Backend/API Development  
tmux new-window -t maxfinder-build -n "backend" -c "$(pwd)"
tmux send-keys -t maxfinder-build:backend "echo 'Backend Development Starting...' && ./scripts/build_backend.sh" Enter

# Window 3: Database Setup
tmux new-window -t maxfinder-build -n "database" -c "$(pwd)"
tmux send-keys -t maxfinder-build:database "echo 'Database Setup Starting...' && ./scripts/setup_database.sh" Enter

# Window 4: Tier 1-3 Scrapers (Major retailers)
tmux new-window -t maxfinder-build -n "scrapers-t1" -c "$(pwd)"
tmux send-keys -t maxfinder-build:scrapers-t1 "echo 'Tier 1-3 Scrapers Starting...' && ./scripts/build_scrapers_t1.sh" Enter

# Window 5: Tier 4-6 Scrapers (Boutiques & outlets)
tmux new-window -t maxfinder-build -n "scrapers-t2" -c "$(pwd)"
tmux send-keys -t maxfinder-build:scrapers-t2 "echo 'Tier 4-6 Scrapers Starting...' && ./scripts/build_scrapers_t2.sh" Enter

# Window 6: Notifications & Monitoring
tmux new-window -t maxfinder-build -n "notifications" -c "$(pwd)"
tmux send-keys -t maxfinder-build:notifications "echo 'Notifications System Starting...' && ./scripts/build_notifications.sh" Enter

# Window 7: Task Monitor (tracks task.md progress)
tmux new-window -t maxfinder-build -n "monitor" -c "$(pwd)"
tmux send-keys -t maxfinder-build:monitor "echo 'Task Monitor Starting...' && ./scripts/task_monitor.sh" Enter

echo -e "${GREEN}✅ Tmux sessions created successfully!${NC}"
echo -e "${YELLOW}📊 Monitor progress with: tmux attach-session -t maxfinder-build${NC}"
echo -e "${BLUE}🔄 Task progress will be tracked in task.md${NC}"

# Show session info
tmux list-sessions
tmux list-windows -t maxfinder-build

echo -e "${GREEN}🎯 One-shot build initiated! All systems are go!${NC}"
echo "📝 Check logs in ./logs/ directory"
echo "🖥️  Attach to session: tmux attach-session -t maxfinder-build"
echo "📋 View task progress: cat task.md | grep -E '(COMPLETED|IN_PROGRESS|PENDING)'"

# Create a completion tracker
cat > build_status.sh << 'EOF'
#!/bin/bash
while true; do
    clear
    echo "=== Air Max 1 Finder Build Status ==="
    echo "🕐 $(date)"
    echo ""
    
    # Count task completion
    total_tasks=$(grep -c "^\[" task.md 2>/dev/null || echo "0")
    completed_tasks=$(grep -c "^\[x\]" task.md 2>/dev/null || echo "0")
    in_progress_tasks=$(grep -c "^\[~\]" task.md 2>/dev/null || echo "0")
    
    if [ $total_tasks -gt 0 ]; then
        completion_percent=$((completed_tasks * 100 / total_tasks))
        echo "📊 Progress: $completed_tasks/$total_tasks tasks ($completion_percent%)"
        echo "🔄 In Progress: $in_progress_tasks tasks"
    else
        echo "📋 Task file not found or empty"
    fi
    
    echo ""
    echo "=== Tmux Sessions ==="
    tmux list-windows -t maxfinder-build 2>/dev/null || echo "No active sessions"
    
    sleep 10
done
EOF

chmod +x build_status.sh

echo -e "${BLUE}💡 Run './build_status.sh' in another terminal to monitor progress${NC}"
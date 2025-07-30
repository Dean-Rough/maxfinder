#!/bin/bash

# Task Monitor Script
# Real-time monitoring of task.md progress during build

set -e

echo "📊 Starting Task Monitor..."
echo "🔄 Monitoring task.md progress in real-time"

# Create logs directory if it doesn't exist
mkdir -p logs

# Function to count tasks
count_tasks() {
    local status="$1"
    local pattern=""
    
    case $status in
        "completed")
            pattern="^\[x\]"
            ;;
        "in_progress") 
            pattern="^\[~\]"
            ;;
        "pending")
            pattern="^\[ \]"
            ;;
        "total")
            pattern="^\[.*\]"
            ;;
    esac
    
    if [ -f "../task.md" ]; then
        grep -c "$pattern" ../task.md 2>/dev/null || echo "0"
    else
        echo "0"
    fi
}

# Function to get current build phase
get_build_phase() {
    local completed=$(count_tasks "completed")
    
    if [ $completed -le 50 ]; then
        echo "Phase 1: Infrastructure & Database"
    elif [ $completed -le 90 ]; then
        echo "Phase 2: Core Scrapers"
    elif [ $completed -le 180 ]; then
        echo "Phase 3: Frontend & API"
    elif [ $completed -le 290 ]; then
        echo "Phase 4: Remaining Scrapers"
    elif [ $completed -le 330 ]; then
        echo "Phase 5: Notifications & Monitoring"
    else
        echo "Phase 6: Integration & Testing"
    fi
}

# Function to calculate progress percentage
calculate_progress() {
    local completed=$(count_tasks "completed")
    local total=$(count_tasks "total")
    
    if [ $total -gt 0 ]; then
        echo $((completed * 100 / total))
    else
        echo "0"
    fi
}

# Function to estimate completion time
estimate_completion() {
    local completed=$(count_tasks "completed")
    local total=$(count_tasks "total")
    local progress_percent=$(calculate_progress)
    
    if [ $progress_percent -gt 0 ]; then
        local elapsed_minutes=$(($(date +%s) - start_time))
        local estimated_total=$(((elapsed_minutes * 100) / progress_percent))
        local remaining=$((estimated_total - elapsed_minutes))
        
        if [ $remaining -gt 0 ]; then
            local hours=$((remaining / 3600))
            local minutes=$(((remaining % 3600) / 60))
            echo "${hours}h ${minutes}m remaining"
        else
            echo "Completing soon..."
        fi
    else
        echo "Calculating..."
    fi
}

# Function to get recent completions
get_recent_completions() {
    if [ -f "logs/task_completions.log" ]; then
        tail -5 logs/task_completions.log | while read line; do
            echo "  ✅ $line"
        done
    fi
}

# Function to update progress bar
draw_progress_bar() {
    local percent=$1
    local width=50
    local filled=$((percent * width / 100))
    local empty=$((width - filled))
    
    printf "["
    printf "%*s" $filled | tr ' ' '█'
    printf "%*s" $empty | tr ' ' '░'
    printf "] %d%%\n" $percent
}

# Function to log task completion
log_task_completion() {
    local current_completed=$(count_tasks "completed")
    
    if [ $current_completed -gt $last_completed ]; then
        local new_completions=$((current_completed - last_completed))
        local timestamp=$(date '+%H:%M:%S')
        echo "$timestamp: $new_completions task(s) completed (Total: $current_completed)" >> logs/task_completions.log
        last_completed=$current_completed
    fi
}

# Function to check for build errors
check_build_status() {
    local error_count=0
    
    # Check for error patterns in recent logs
    if find logs -name "*.log" -mmin -5 -exec grep -l "ERROR\|FAILED\|Exception" {} \; 2>/dev/null | head -1 >/dev/null; then
        error_count=1
    fi
    
    if [ $error_count -gt 0 ]; then
        echo "⚠️  Build errors detected - check logs"
    else
        echo "✅ Build running smoothly"
    fi
}

# Initialize variables
start_time=$(date +%s)
last_completed=$(count_tasks "completed")
iteration=0

echo "🎯 Target: 322 tasks for complete Air Max 1 Finder build"
echo "⏰ Started at: $(date '+%Y-%m-%d %H:%M:%S')"
echo ""

# Main monitoring loop
while true; do
    clear
    
    # Header
    echo "════════════════════════════════════════════════════════════════"
    echo "🕷️  AIR MAX 1 FINDER - ONE-SHOT BUILD MONITOR"
    echo "════════════════════════════════════════════════════════════════"
    echo ""
    
    # Get current stats
    completed=$(count_tasks "completed")
    in_progress=$(count_tasks "in_progress")
    pending=$(count_tasks "pending")
    total=$(count_tasks "total")
    progress_percent=$(calculate_progress)
    build_phase=$(get_build_phase)
    
    # Progress overview
    echo "📊 PROGRESS OVERVIEW"
    echo "────────────────────────────────────────────────────────────────"
    echo "Current Phase: $build_phase"
    echo "Build Time: $(($(date +%s) - start_time)) seconds"
    echo "Estimated: $(estimate_completion)"
    echo ""
    
    # Progress bar
    echo "🎯 COMPLETION STATUS"
    echo "────────────────────────────────────────────────────────────────"
    draw_progress_bar $progress_percent
    echo "✅ Completed: $completed/$total tasks"
    echo "🔄 In Progress: $in_progress tasks"
    echo "⏳ Pending: $pending tasks"
    echo ""
    
    # Build health
    echo "🏥 BUILD HEALTH"
    echo "────────────────────────────────────────────────────────────────"
    check_build_status
    echo ""
    
    # Recent activity
    echo "📝 RECENT COMPLETIONS"
    echo "────────────────────────────────────────────────────────────────"
    get_recent_completions
    echo ""
    
    # Tmux sessions status
    echo "🖥️  TMUX SESSIONS STATUS"
    echo "────────────────────────────────────────────────────────────────"
    if tmux list-sessions 2>/dev/null | grep maxfinder-build >/dev/null; then
        tmux list-windows -t maxfinder-build 2>/dev/null | while read line; do
            echo "  $line"
        done
    else
        echo "  No active tmux sessions"
    fi
    echo ""
    
    # Performance metrics
    echo "⚡ PERFORMANCE METRICS"
    echo "────────────────────────────────────────────────────────────────"
    if [ $iteration -gt 0 ]; then
        local tasks_per_minute=$(((completed * 60) / (($(date +%s) - start_time))))
        echo "  Tasks/minute: $tasks_per_minute"
        echo "  Update cycle: #$iteration"
    fi
    
    # Footer
    echo ""
    echo "════════════════════════════════════════════════════════════════"
    echo "Last updated: $(date '+%H:%M:%S') | Press Ctrl+C to exit"
    echo "Log files: logs/ | Task file: task.md"
    echo "════════════════════════════════════════════════════════════════"
    
    # Log completion tracking
    log_task_completion
    
    # Check if build is complete
    if [ $completed -eq $total ] && [ $total -gt 0 ]; then
        echo ""
        echo "🎉🎉🎉 BUILD COMPLETED! 🎉🎉🎉"
        echo "✅ All $total tasks completed successfully!"
        echo "⏱️  Total build time: $(($(date +%s) - start_time)) seconds"
        echo "🚀 Air Max 1 Finder is ready!"
        
        # Log final completion
        echo "$(date '+%Y-%m-%d %H:%M:%S'): BUILD COMPLETED - All $total tasks finished in $(($(date +%s) - start_time)) seconds" >> logs/build_completion.log
        break
    fi
    
    # Increment iteration and wait
    iteration=$((iteration + 1))
    sleep 10
done

echo ""
echo "📊 Task monitoring completed"
echo "📋 Check logs/task_completions.log for detailed progress"
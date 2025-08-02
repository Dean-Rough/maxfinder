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

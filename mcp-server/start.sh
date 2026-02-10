#!/bin/bash

# TradeCat MCP Server Startup Script
# Usage: ./start.sh [start|stop|status]

set -e

MCP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PID_FILE="$MCP_DIR/run/mcp-server.pid"
LOG_FILE="$MCP_DIR/logs/mcp-server.log"

start() {
    if [ -f "$PID_FILE" ] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
        echo "MCP Server is already running (PID: $(cat "$PID_FILE"))"
        exit 1
    fi

    echo "Starting TradeCat MCP Server..."
    
    mkdir -p "$MCP_DIR/run" "$MCP_DIR/logs"
    
    cd "$MCP_DIR"
    nohup npm start > "$LOG_FILE" 2>&1 &
    echo $! > "$PID_FILE"
    
    sleep 2
    
    if kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
        echo "MCP Server started successfully (PID: $(cat "$PID_FILE"))"
        echo "  HTTP API:    http://localhost:3001"
        echo "  SSE Stream:  http://localhost:3002/sse/subscribe"
        echo "  WebSocket:   ws://localhost:3003"
    else
        echo "Failed to start MCP Server"
        rm -f "$PID_FILE"
        exit 1
    fi
}

stop() {
    if [ ! -f "$PID_FILE" ]; then
        echo "MCP Server is not running"
        exit 1
    fi

    PID=$(cat "$PID_FILE")
    echo "Stopping MCP Server (PID: $PID)..."
    
    if kill -0 "$PID" 2>/dev/null; then
        kill "$PID"
        sleep 2
        
        if kill -0 "$PID" 2>/dev/null; then
            echo "Force killing..."
            kill -9 "$PID"
        fi
    fi
    
    rm -f "$PID_FILE"
    echo "MCP Server stopped"
}

status() {
    if [ -f "$PID_FILE" ] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
        echo "MCP Server is running (PID: $(cat "$PID_FILE"))"
        echo "  HTTP API:    http://localhost:3001"
        echo "  SSE Stream:  http://localhost:3002/sse/subscribe"
        echo "  WebSocket:   ws://localhost:3003"
    else
        echo "MCP Server is not running"
        rm -f "$PID_FILE"
    fi
}

case "${1:-start}" in
    start)
        start
        ;;
    stop)
        stop
        ;;
    status)
        status
        ;;
    restart)
        stop
        sleep 2
        start
        ;;
    *)
        echo "Usage: $0 [start|stop|status|restart]"
        exit 1
        ;;
esac

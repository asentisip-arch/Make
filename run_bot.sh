#!/data/data/com.termux/files/usr/bin/bash

case $1 in
start)
    echo "Starting bot..."
    nohup python3 bot_termux_ai_links.py > bot.log 2>&1 &
    echo $! > bot.pid
    echo "Bot started (PID $(cat bot.pid))"
    ;;
stop)
    echo "Stopping bot..."
    kill $(cat bot.pid) 2>/dev/null
    rm -f bot.pid
    echo "Bot stopped"
    ;;
restart)
    $0 stop
    $0 start
    ;;
*)
    echo "Usage: $0 {start|stop|restart}"
    ;;
esac

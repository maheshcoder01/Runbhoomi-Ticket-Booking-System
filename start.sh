#!/usr/bin/env bash
# Runbhoomi Ticket Booking System - Linux/Mac Launcher

# Move into the project root folder
cd "$(dirname "$0")" || exit 1

echo "========================================================"
echo "       Runbhoomi Ticket Booking System - Launcher"
echo "========================================================"
echo ""

# 1. Check if Python is installed
if command -v python3 >/dev/null 2>&1; then
    PYTHON_CMD="python3"
elif command -v python >/dev/null 2>&1; then
    PYTHON_CMD="python"
else
    echo "[ERROR] Python is not installed."
    echo "Please install Python 3 and try again."
    read -r -p "Press Enter to exit..."
    exit 1
fi

"$PYTHON_CMD" --version
echo ""

# 2. Install requirements from requirements.txt if Flask is not installed
if ! "$PYTHON_CMD" -c "import flask" >/dev/null 2>&1; then
    echo "[INFO] Flask is not installed. Installing requirements..."
    "$PYTHON_CMD" -m pip install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "[ERROR] Failed to install packages from requirements.txt."
        read -r -p "Press Enter to exit..."
        exit 1
    fi
    echo "[OK] Requirements installed successfully."
    echo ""
else
    echo "[OK] Flask is already installed."
    echo ""
fi

# 3. Open browser automatically after 2 seconds (gives Flask time to start)
URL="http://127.0.0.1:5000"
(
    sleep 2
    if command -v xdg-open >/dev/null 2>&1; then
        xdg-open "$URL" >/dev/null 2>&1 &
    elif command -v open >/dev/null 2>&1; then
        open "$URL" >/dev/null 2>&1 &
    else
        echo "[INFO] Please open $URL in your browser."
    fi
) &

# 4. Start the Flask server (foreground so logs stay visible)
echo "[INFO] Starting Flask server at $URL ..."
echo "[INFO] Press Ctrl+C to stop the server."
echo ""
"$PYTHON_CMD" app.py

# 5. Keep window open after server stops
echo ""
echo "[INFO] Server stopped."
read -r -p "Press Enter to close..."

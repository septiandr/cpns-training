#!/bin/bash

# Arahkan direktori kerja ke folder cpns (aman meski dipanggil via symlink)
cd "/Users/risanggalih/Desktop/cpns" || exit 1

# Pastikan Node/NPM (NVM & Homebrew) tersedia di PATH
export PATH="$HOME/.nvm/versions/node/v22.16.0/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
[ -s "$HOME/.nvm/nvm.sh" ] && source "$HOME/.nvm/nvm.sh" >/dev/null 2>&1

PORT=5173

echo "=========================================================="
echo "   🎯 CPNS TACTICAL DRILL 2026 (KEPMENPAN-RB 674/2026)"
echo "=========================================================="
echo ""

# Hentikan proses lama di port 5173 jika ada
OLD_PID=$(lsof -ti:$PORT)
if [ -n "$OLD_PID" ]; then
  echo "Menghentikan server sebelumnya di port $PORT (PID: $OLD_PID)..."
  kill -9 $OLD_PID 2>/dev/null
  sleep 1
fi

# Buka browser otomatis
BRAVE_BIN="/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"
if [ -f "$BRAVE_BIN" ]; then
  echo "Membuka CPNS Tactical di Brave Browser (http://localhost:$PORT)..."
  (sleep 1.5 && "$BRAVE_BIN" --profile-directory="Profile 9" "http://localhost:$PORT" >/dev/null 2>&1 && open -a "Brave Browser") &
else
  echo "Membuka CPNS Tactical di browser default (http://localhost:$PORT)..."
  (sleep 1.5 && open "http://localhost:$PORT") &
fi

echo "Server aktif di http://localhost:$PORT"
echo "[Tekan CTRL + C di terminal ini untuk berhenti]"
echo ""

npm run dev -- --port $PORT

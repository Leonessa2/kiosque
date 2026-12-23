UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36'
curl -s -A "$UA" "https://fonts.googleapis.com/css2?family=$1&display=swap" | tr '\n' ' ' | grep -oE '/\* latin \*/ [^}]*' | head -1 | grep -oE 'https[^)]*woff2' | xargs curl -s -o $2; ls -la $2 | awk '{print $5,$9}'

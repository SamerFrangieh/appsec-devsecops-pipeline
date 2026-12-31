U=http://localhost:5000
J=$(mktemp)
t() { echo; echo "== $1 (want: $2)"; shift 2; curl -s -w '\n[HTTP %{http_code}]\n' "$@"; }

t "SQL injection" "[]" -G "$U/search" --data-urlencode "q=' OR '1'='1"
t "Reflected XSS" "&lt;script&gt;" -G "$U/greet" --data-urlencode "name=<script>alert(1)</script>"
TOKEN=$(curl -s -c $J -b $J $U/comments | grep -o 'value="[^"]*"' | head -1 | cut -d'"' -f2)
t "Stored XSS" "&lt;script&gt;" -b $J -c $J "$U/comments" --data-urlencode "csrf_token=$TOKEN" --data-urlencode "text=<script>alert(1)</script>"
t "Normal login" "Logged in as user 1" -b $J -c $J "$U/login" -d "username=sam&password=sam123"
t "Own profile" "sam's data" -b $J "$U/profile/1"
t "IDOR" "403" -b $J "$U/profile/2"
t "CSRF, no token" "400" -b $J "$U/change-email" -d "email=hacked@evil.com"
t "Old forged cookie" "Please log in first" -H "Cookie: session=eyJ1c2VyX2lkIjoyfQ.azUYLQ.vvluUq8NddLvQK8XJHtcrRBz-Pg" "$U/profile/2"
echo "<script>alert(1)</script>" > /tmp/evil.html
t "HTML upload" "400" -F "file=@/tmp/evil.html" "$U/upload"
t "Crash page" "404" "$U/crash"

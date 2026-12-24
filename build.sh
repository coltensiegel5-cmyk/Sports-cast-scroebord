set -eu
mkdir -p preview/logos
for id in chi gb det min nyg nyj wsh hou mia sf car sea lar; do
  file="preview/logos/$id.png"
  curl -fsSL --retry 2 --max-time 15 "https://a.espncdn.com/i/teamlogos/nfl/500/$id.png" -o "$file" || curl -fsSL "https://a.espncdn.com/i/teamlogos/nfl/500-dark/$id.png" -o "$file"
  test "$(od -An -tx1 -N4 "$file" | tr -d ' ')" = 89504e47
  echo "Validated $id PNG"
done

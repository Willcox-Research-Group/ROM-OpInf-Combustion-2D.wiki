#!/bin/zsh
# movie.sh

set -e

# Lossless mp4 (large, high-quality for Google Drive)
ffmpeg -framerate 20 -pattern_type glob -i "${1}_000[0123]*.png" -qscale:v 5 out.avi
ffmpeg -i out.avi -c copy -map 0 ${1}.mp4
rm out.avi

# Smaller GIF for Wiki
ffmpeg -framerate 20 -pattern_type glob -i "${1}_*.png" ${1}.gif


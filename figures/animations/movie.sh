#!/bin/zsh
# movie.sh

# ARGUMENTS:
#    $1: folder (sensitivity, comparison)
#    $2: file prefix (pressure, temperature, etc.)

PREFIX="${1}/${2}"
SCALE="450"
COLORS="64"
if [[ "${1}" == "other" ]]; then
    SCALE="1800"
    COLORS="256"
fi

set -e

# Lossless mp4 (large, high-quality)
ffmpeg -y -framerate 20 -pattern_type glob -i "${PREFIX}_*.png" -qscale:v 0 out.avi
ffmpeg -y -i out.avi -c copy -map 0 ${PREFIX}.mp4

# Smaller GIF for Wiki
ffmpeg -y -i "${PREFIX}_000001.png" -vf palettegen=${COLORS} palette.png
ffmpeg -y -pattern_type glob -i "${PREFIX}_*.png" -i palette.png -filter_complex "fps=20,scale=${SCALE}:-1:flags=lanczos[x];[x][1:v]paletteuse" ${PREFIX}.gif
gifsicle -O3 ${PREFIX}.gif -o ${PREFIX}.gif


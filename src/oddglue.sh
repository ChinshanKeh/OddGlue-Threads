#!/bin/sh
# OddGlue Threads: makes one Threads video ready for Photos. Usage: dash oddglue.sh og-<32 hex digits>
# Progress for the shortcut: ID.state holds "work STAGE", "fail STAGE", "done" or "done large". ID.beat grows while ffmpeg runs.
# Only uses commands and constructs that have already worked in a-Shell mini on a real iPhone.
set -eu
id=${1:-}
hex=${id#og-}
case "$id" in og-*) ;; *) exit 2;; esac
case "$hex" in *[!0123456789abcdef]*) exit 2;; esac
[ "${#hex}" -eq 32 ] || exit 2
v=$id.src.mp4
a=$id.snd.m4a
part=$id.part.mp4
stage=start
end=done
at(){ stage=$1; printf 'work %s\n' "$1" > "$id.state"; }
finish(){
 rc=$?
 trap - EXIT
 rm -f "$v" "$a" "$part" "$id.job" "$id.info" "$id.log"
 if [ "$rc" = 0 ]; then echo "$end" > "$id.state"; else rm -f "$id.mp4"; printf 'fail %s\n' "$stage" > "$id.state"; fi
 exit "$rc"
}
trap finish EXIT
umask 077
at start
# Leftovers of an earlier run that was interrupted.
for f in og-????????????????????????????????.*; do
 case "$f" in "$id".*) ;; *) rm -f "$f";; esac
done
rm -f oddglue.busy oddglue.died
at job
{ read -r vurl; read -r aurl; read -r kb; } < "$id.job"
# Scriptable worked the bitrate out from Threads' own figures. A missing figure must never stop the conversion.
case "$kb" in ''|*[!0-9]*) kb=12000;; esac
stream(){ ffprobe -v error -select_streams "$2:0" -show_entries stream=codec_name -of csv=p=0 "$1" 2> "$id.log" | grep '[a-z]'; }
# Shortcuts has already downloaded the files. Fetch again only when one did not arrive intact.
need(){
 if test -s "$1" && stream "$1" "$2" > "$id.info"; then return 0; fi
 case "$3" in https://*.cdninstagram.com/*|https://*.fbcdn.net/*|https://*.fbsbx.com/*) ;; *) exit 4;; esac
 host=${3#https://}
 case "${host%%/*}" in *[!a-zA-Z0-9.-]*) exit 4;; esac
 curl -gfSs --proto '=https' --proto-redir '=https' --max-redirs 4 -L --retry 2 --max-time 300 -o "$1" "$3" 2> "$id.log"
 stream "$1" "$2" > "$id.info"
}
at video
need "$v" v "$vurl"
at audio
[ "$aurl" = - ] || need "$a" a "$aurl"
at format
probe(){ ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height,pix_fmt,color_transfer -of default=noprint_wrappers=1 "$1" > "$id.info"; }
is(){ grep -Eqx "$1" "$id.info"; }
probe "$v"
size=$(grep -E '^(width|height)=' "$id.info")
hdr=
if is 'color_transfer=(smpte2084|arib-std-b67)'; then hdr=$(grep '^color_transfer=' "$id.info"); fi
if is codec_name=h264; then set -- -c:v copy
elif is codec_name=hevc; then set -- -c:v copy -tag:v hvc1
elif [ -n "$hdr" ]; then
 set -- -c:v hevc_videotoolbox -profile:v main10 -pix_fmt p010le -tag:v hvc1 -color_primaries bt2020 -color_trc "${hdr#*=}" -colorspace bt2020nc -b:v "${kb}k"
elif is 'pix_fmt=(yuv420p|yuvj420p|nv12)' || is 'color_transfer=(bt709|smpte170m|iec61966-2-1)'; then
 set -- -c:v h264_videotoolbox -pix_fmt yuv420p -b:v "${kb}k"
else stage=color; exit 6; fi
if [ "$aurl" = - ]; then set -- -i "$v" -map 0:v:0 -map '0:a:0?' "$@" -c:a aac -b:a 192k
elif [ "$(stream "$a" a)" = aac ]; then set -- -i "$v" -i "$a" -map 0:v:0 -map 1:a:0 "$@" -c:a copy
else set -- -i "$v" -i "$a" -map 0:v:0 -map 1:a:0 "$@" -c:a aac -b:a 192k; fi
at encode
convert(){ ffmpeg -nostdin -hide_banner -nostats -v quiet -y -progress "$id.beat" "$@" -movflags +write_colr "$part" > "$id.log" 2>&1; }
# A keyframe every 120 frames instead of every 12 leaves more bits for the picture. Retry without it if refused.
convert "$@" -g 120 || convert "$@"
at check
probe "$part"
is 'codec_name=(h264|hevc)'
[ "$(grep -E '^(width|height)=' "$id.info")" = "$size" ]
if [ -n "$hdr" ]; then is "$hdr"; is 'pix_fmt=(yuv420p10le|p010le)'; fi
if [ "$aurl" != - ]; then stream "$part" a > "$id.info"; fi
mv "$part" "$id.mp4"
bytes=$(wc -c < "$id.mp4")
if [ "$bytes" -gt 90000000 ]; then end='done large'; fi

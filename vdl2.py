#!/usr/bin/env python3
"""
vdl.py - Dynamic Video Downloader CLI
Powered by yt-dlp
"""

import sys
import os

try:
    import yt_dlp
except ImportError:
    print("❌ yt-dlp belum terinstall!")
    print("   Jalankan: pip install yt-dlp")
    sys.exit(1)

# ─── Warna terminal ───────────────────────────────────────────
RESET  = "\033[0m"
BOLD   = "\033[1m"
GREEN  = "\033[92m"
YELLOW = "\033[93m"
RED    = "\033[91m"
CYAN   = "\033[96m"
DIM    = "\033[2m"

def c(text, color):
    return f"{color}{text}{RESET}"

# ─── Banner ───────────────────────────────────────────────────
def banner():

    print(c("""
╔══════════════════════════════════╗
║       📥 Video Downloader       ║
║      Dynamic yt-dlp CLI         ║
╚══════════════════════════════════╝
""", CYAN))

# ─── Progress hook ────────────────────────────────────────────
def progress_hook(d):

    if d["status"] == "downloading":

        pct   = d.get("_percent_str", "?%").strip()
        speed = d.get("_speed_str", "?").strip()
        eta   = d.get("_eta_str", "?").strip()

        print(
            f"\r  {c('↓', GREEN)} {pct}  "
            f"{c(speed, DIM)}  ETA {eta}    ",
            end="",
            flush=True
        )

    elif d["status"] == "finished":

        print(
            f"\r  {c('✔ Download selesai!', GREEN)}                    "
        )

# ─── Dynamic format selector ──────────────────────────────────
def pilih_format(info):

    formats = info.get("formats", [])

    pilihan_list = []

    print(c("\n  Pilih format tersedia:\n", BOLD))

    # Tombol batal
    print(f"  {c('0', RED)}. Batal / Kembali\n")

    nomor = 1

    for f in formats:

        fid      = f.get("format_id")
        ext      = f.get("ext")
        vcodec   = f.get("vcodec")
        acodec   = f.get("acodec")
        height   = f.get("height")
        abr      = f.get("abr")
        filesize = f.get("filesize")

        # Skip invalid
        if not fid:
            continue

        # Ukuran file
        if filesize:
            size_mb = round(filesize / 1024 / 1024, 1)
            size_text = f"{size_mb} MB"
        else:
            size_text = "? MB"

        # VIDEO
        if vcodec != "none":

            quality = f"{height}p" if height else "video"

            label = (
                f"{quality} | "
                f"{ext.upper()} | "
                f"{size_text}"
            )

        # AUDIO
        else:

            bitrate = (
                f"{int(abr)}kbps"
                if abr else
                "audio"
            )

            label = (
                f"Audio {bitrate} | "
                f"{ext.upper()} | "
                f"{size_text}"
            )

        print(
            f"  {c(str(nomor), YELLOW)}. "
            f"{label}"
        )

        pilihan_list.append({
            "format_id": fid,
            "ext": ext,
            "label": label,
            "vcodec": vcodec,
            "acodec": acodec,
        })

        nomor += 1

    print()

    pilih = input(
        c("  Pilihan format: ", CYAN)
    ).strip()

    # Batal / kembali
    if pilih == "0":
        return None

    try:
        return pilihan_list[int(pilih) - 1]

    except:
        return pilihan_list[0]

# ─── Download ─────────────────────────────────────────────────
def download(url, config):

    fmt   = config["format_id"]
    ext   = config["ext"]
    label = config["label"]

    # Folder output
    output_dir = "/storage/emulated/0/Download/Termux"

    os.makedirs(output_dir, exist_ok=True)

    outtmpl = os.path.join(
        output_dir,
        "%(uploader)s - %(title)s.%(ext)s"
    )

    print(c(f"\n  Format : {label}", DIM))
    print(c(f"  Simpan : {output_dir}", DIM))
    print()

    ydl_opts = {

        "format": fmt,

        "outtmpl": outtmpl,

        "progress_hooks": [
            progress_hook
        ],

        "quiet": False,

        "merge_output_format": "mp4",

        # TikTok tanpa watermark
        "extractor_args": {
            "tiktok": {
                "api_hostname": [
                    "api22-normal-c-useast2a.tiktokv.com"
                ]
            }
        },
    }

    # Auto convert audio
    if config["vcodec"] == "none":

        ydl_opts["postprocessors"] = [{

            "key": "FFmpegExtractAudio",

            "preferredcodec": "mp3",

            "preferredquality": "192",

        }]

    try:

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:

            print(c(
                "  Mengambil info video...",
                DIM
            ))

            info = ydl.extract_info(
                url,
                download=False
            )

            judul = info.get(
                "title",
                "Unknown"
            )

            durasi = (
                info.get("duration_string")
                or
                str(info.get("duration", "?")) + "s"
            )

            platform = info.get(
                "extractor_key",
                "Unknown"
            )

            print(
                f"  📹 {c(judul, BOLD)}"
            )

            print(
                f"  ⏱  {durasi}  |  "
                f"{c(platform, YELLOW)}"
            )

            print()

            ydl.download([url])

            print(c(
                f"\n  📁 File tersimpan di:",
                GREEN
            ))

            print(c(
                f"     {output_dir}",
                CYAN
            ))

    except yt_dlp.utils.DownloadError as e:

        print(c(
            f"\n  ✘ Gagal download:",
            RED
        ))

        print(c(
            f"    {e}",
            YELLOW
        ))

    except KeyboardInterrupt:

        print(c(
            "\n\n  ⚠ Download dibatalkan.",
            YELLOW
        ))

# ─── Main ─────────────────────────────────────────────────────
def main():

    banner()

    # URL via argumen
    if len(sys.argv) > 1:

        url = sys.argv[1].strip()

        try:

            with yt_dlp.YoutubeDL({
                "quiet": True
            }) as ydl:

                info = ydl.extract_info(
                    url,
                    download=False
                )

            config = pilih_format(info)

            # batal
            if config is None:

                print(c(
                    "\n  ⚠ Dibatalkan.\n",
                    YELLOW
                ))

                return

            download(url, config)

        except Exception as e:

            print(c(
                f"\n  ✘ Error:",
                RED
            ))

            print(c(
                f"    {e}",
                YELLOW
            ))

        return

    # Interactive mode
    print(c(
        "  Ketik URL video, atau 'q' untuk keluar.\n",
        DIM
    ))

    while True:

        try:

            url = input(
                c("  🔗 URL: ", CYAN)
            ).strip()

        except (
            KeyboardInterrupt,
            EOFError
        ):

            print(c(
                "\n\n  Sampai jumpa! 👋",
                GREEN
            ))

            break

        if not url:
            continue

        if url.lower() in (
            "q",
            "quit",
            "exit",
            "keluar"
        ):

            print(c(
                "\n  Sampai jumpa! 👋",
                GREEN
            ))

            break

        if not url.startswith("http"):

            print(c(
                "  ⚠ URL tidak valid.\n",
                YELLOW
            ))

            continue

        try:

            with yt_dlp.YoutubeDL({
                "quiet": True
            }) as ydl:

                info = ydl.extract_info(
                    url,
                    download=False
                )

            config = pilih_format(info)

            # kembali
            if config is None:

                print(c(
                    "\n  ⚠ Kembali ke menu.\n",
                    YELLOW
                ))

                continue

            download(url, config)

        except Exception as e:

            print(c(
                f"\n  ✘ Error:",
                RED
            ))

            print(c(
                f"    {e}",
                YELLOW
            ))

        print(c(
            "\n" + "─" * 40 + "\n",
            DIM
        ))

# ─── Run ──────────────────────────────────────────────────────
if __name__ == "__main__":
    main()

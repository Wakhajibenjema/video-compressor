
import subprocess
import time
import re
from pathlib import Path

VIDEO_EXT = {
    ".mp4", ".mkv", ".avi", ".mov",
    ".webm", ".m4v"
}

PROFILES = {
    "1": ("HIGH", 3000),
    "2": ("MEDIUM HIGH", 2500),
    "3": ("MEDIUM", 2000),
    "4": ("LOW", 1500),
}


def probe(path, entries):
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", entries,
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(path)
    ]

    r = subprocess.run(cmd, capture_output=True, text=True)

    if r.returncode != 0:
        raise RuntimeError("Gagal membaca video")

    return r.stdout.strip()


def parse_time(value):
    value = value.strip()

    try:
        if ":" in value:
            p = [float(x) for x in value.split(":")]

            if len(p) == 3:
                h, m, s = p
            elif len(p) == 2:
                h = 0
                m, s = p
            else:
                raise ValueError()

            if h < 0 or m < 0 or m >= 60 or s < 0 or s >= 60:
                raise ValueError()

            return h * 3600 + m * 60 + s

        result = float(value)

        if result < 0:
            raise ValueError()

        return result

    except ValueError:
        raise ValueError("Format waktu tidak valid")


def time_label(seconds):
    seconds = int(seconds)
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    return f"{h:02d}-{m:02d}-{s:02d}"


def display_time(seconds):
    seconds = int(seconds)
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    return f"{h:02d}:{m:02d}:{s:02d}"


def get_videos():
    return sorted([
        p for p in Path.cwd().iterdir()
        if p.is_file()
        and p.suffix.lower() in VIDEO_EXT
        and "_HEVC_" not in p.stem
    ])


def choose_videos(videos):
    print("\n========== PILIH VIDEO ==========\n")

    for i, video in enumerate(videos, 1):
        size = video.stat().st_size / 1e9
        print(f"{i}. {video.name} ({size:.2f} GB)")

    print("\nA. Semua video")
    print("M. Pilih beberapa video")
    print("0. Keluar")

    choice = input("\nPilihan: ").strip().lower()

    if choice == "0":
        return []

    if choice == "a":
        return videos[:]

    if choice == "m":
        choice = input(
            "Masukkan nomor video (contoh 1,2,3): "
        ).strip()

    try:
        indexes = [int(x.strip()) for x in choice.split(",")]

        if not indexes or len(set(indexes)) != len(indexes):
            raise ValueError()

        if any(i < 1 or i > len(videos) for i in indexes):
            raise ValueError()

        return [videos[i - 1] for i in indexes]

    except ValueError:
        print("Pilihan video tidak valid.")
        return []


def choose_mode():
    print("\n========== PILIH MODE ==========")
    print("1. Full Video")
    print("2. Clip / Potong Video")
    print("0. Kembali")

    choice = input("\nPilih mode: ").strip()

    if choice == "1":
        return "full"

    if choice == "2":
        return "clip"

    return None


def choose_clip(videos):
    durations = {}

    try:
        for video in videos:
            durations[video] = float(
                probe(video, "format=duration")
            )
    except Exception as e:
        print(f"Gagal membaca durasi: {e}")
        return None

    print("\n========== DURASI VIDEO ==========")

    for video, duration in durations.items():
        print(f"{video.name}: {display_time(duration)}")

    print("\nFormat waktu:")
    print("00:10:00 = 10 menit")
    print("10:00    = 10 menit")
    print("600      = 600 detik")

    try:
        start = parse_time(input("\nMulai   : "))
        end = parse_time(input("Selesai : "))

        if end <= start:
            print("Waktu selesai harus lebih besar dari mulai.")
            return None

        invalid = [
            video.name for video, duration in durations.items()
            if end > duration
        ]

        if invalid:
            print("\nDurasi clip melebihi durasi video:")
            for name in invalid:
                print(f"- {name}")
            return None

        return start, end

    except ValueError as e:
        print(f"\n{e}")
        return None


def choose_quality():
    print("\n========== PILIH KUALITAS ==========")

    for key, (name, bitrate) in PROFILES.items():
        print(f"{key}. {name:<12} {bitrate} kbps")

    print("0. Kembali")

    choice = input("\nPilih kualitas: ").strip()

    return PROFILES.get(choice)


def choose_naming():
    print("\n========== NAMA OUTPUT ==========")
    print("1. Nama otomatis")
    print("2. Custom suffix")
    print("\nContoh custom suffix: Wakhaji")

    choice = input("\nPilih nama: ").strip()

    if choice == "1":
        return ""

    if choice == "2":
        suffix = input("Masukkan suffix: ").strip()

        suffix = re.sub(r'[\\/:*?"<>|]', "_", suffix)
        suffix = suffix.strip(" ._")

        if not suffix:
            print("Nama suffix tidak boleh kosong.")
            return None

        return suffix

    return None


def make_output(source, mode, clip, bitrate, suffix):
    name = source.stem

    if mode == "clip":
        name += (
            f"_CLIP_{time_label(clip[0])}"
            f"_{time_label(clip[1])}"
        )

    if suffix:
        name += f"_{suffix}"

    name += f"_HEVC_{bitrate}k"

    output = source.with_name(name + ".mp4")

    # Jangan menimpa file yang sudah ada
    counter = 2

    while output.exists():
        output = source.with_name(
            f"{name}_{counter}.mp4"
        )
        counter += 1

    return output


def compress(source, mode, clip, quality, bitrate, suffix):
    duration_original = float(
        probe(source, "format=duration")
    )

    if mode == "clip":
        start, end = clip
        duration = end - start
    else:
        start = 0
        duration = duration_original

    original_size = source.stat().st_size

    output = make_output(
        source, mode, clip, bitrate, suffix
    )

    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel", "error",
        "-y"
    ]

    if mode == "clip":
        cmd += ["-ss", str(start)]

    cmd += ["-i", str(source)]

    if mode == "clip":
        cmd += ["-t", str(duration)]

    cmd += [
        "-map", "0:v:0",
        "-map", "0:a?",

        "-c:v", "hevc_mediacodec",
        "-bitrate_mode", "1",
        "-b:v", f"{bitrate}k",

        "-c:a", "aac",
        "-b:a", "128k",

        "-movflags", "+faststart",
        "-progress", "pipe:1",
        "-nostats",
        str(output)
    ]

    estimated = duration * (bitrate + 128) * 1000 / 8

    print("\n================================")
    print("    WAKHAJI VIDEO COMPRESSOR")
    print("================================")
    print(f"Video     : {source.name}")
    print(f"Mode      : {mode.upper()}")
    print(f"Quality   : {quality}")
    print(f"Bitrate   : {bitrate} kbps")
    print(f"Durasi    : {display_time(duration)}")
    print(f"Estimasi  : {estimated / 1e6:.1f} MB")
    print("Encoder   : HEVC MediaCodec")
    print("Audio     : AAC 128 kbps")
    print("--------------------------------")
    print("Encoding dimulai...\n")

    start_time = time.time()
    process = None

    try:
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1
        )

        speed = "0x"

        for line in process.stdout:
            line = line.strip()

            if line.startswith("out_time_us="):
                try:
                    current = int(line.split("=")[1]) / 1e6
                    percent = min(current / duration * 100, 100)

                    elapsed = time.time() - start_time

                    remaining = (
                        elapsed * (duration - current) / current
                        if current > 0 else 0
                    )

                    filled = int(25 * percent / 100)
                    bar = "#" * filled + "-" * (25 - filled)

                    print(
                        f"\r[{bar}] {percent:5.1f}% "
                        f"| Sisa: {remaining/60:.1f} menit "
                        f"| Speed: {speed}",
                        end="",
                        flush=True
                    )

                except (ValueError, ZeroDivisionError):
                    pass

            elif line.startswith("speed="):
                speed = line.split("=")[1]

        process.wait()
        errors = process.stderr.read()

        print()

        if process.returncode != 0:
            raise RuntimeError(
                errors[-2000:] or "FFmpeg gagal"
            )

        if not output.exists() or output.stat().st_size == 0:
            raise RuntimeError("File output tidak valid")

        final_size = output.stat().st_size
        elapsed = time.time() - start_time

        if mode == "clip":
            reference_size = (
                original_size * duration / duration_original
            )
        else:
            reference_size = original_size

        saved = reference_size - final_size

        print("\n========== SELESAI ==========")
        print(f"Ukuran hasil : {final_size / 1e6:.2f} MB")

        if saved > 0:
            print(f"Hemat        : {saved / 1e6:.2f} MB")
            print(
                f"Penghematan  : "
                f"{saved / reference_size * 100:.1f}%"
            )
        else:
            print("Ukuran hasil lebih besar.")

        print(f"Waktu        : {elapsed / 60:.1f} menit")
        print(f"Output       : {output}")

        return {
            "video": source.name,
            "output": output.name,
            "size": final_size,
            "time": elapsed,
            "success": True
        }

    except KeyboardInterrupt:
        print("\nEncoding dibatalkan.")

        if process and process.poll() is None:
            process.terminate()
            process.wait()

        if output.exists():
            output.unlink()

        return {
            "video": source.name,
            "success": False
        }

    except Exception as e:
        print(f"\nERROR: {e}")

        if output.exists():
            output.unlink()

        return {
            "video": source.name,
            "success": False
        }


def main():
    print("\n========================================")
    print("       WAKHAJI VIDEO COMPRESSOR v2")
    print("========================================")

    videos = get_videos()

    if not videos:
        print("\nTidak ada video ditemukan.")
        return

    selected = choose_videos(videos)

    if not selected:
        return

    mode = choose_mode()

    if mode is None:
        return

    clip = None

    if mode == "clip":
        clip = choose_clip(selected)

        if clip is None:
            return

    quality_data = choose_quality()

    if quality_data is None:
        return

    quality, bitrate = quality_data

    suffix = choose_naming()

    if suffix is None:
        return

    print("\n========== KONFIRMASI ==========")
    print(f"Jumlah video : {len(selected)}")
    print(f"Mode         : {mode.upper()}")
    print(f"Kualitas     : {quality}")
    print(f"Bitrate      : {bitrate} kbps")
    print(f"Nama output  : {suffix or 'Otomatis'}")

    if clip:
        print(f"Mulai        : {display_time(clip[0])}")
        print(f"Selesai      : {display_time(clip[1])}")

    print("\nDaftar video:")
    for video in selected:
        print(f"- {video.name}")

    confirm = input("\nMulai encoding? (y/n): ").lower()

    if confirm != "y":
        print("Dibatalkan.")
        return

    results = []

    for index, video in enumerate(selected, 1):
        print(
            f"\n\n========== VIDEO {index}/{len(selected)} =========="
        )

        result = compress(
            video,
            mode,
            clip,
            quality,
            bitrate,
            suffix
        )

        if result:
            results.append(result)

    print("\n================================")
    print("         BATCH SUMMARY")
    print("================================")

    success = [r for r in results if r["success"]]
    failed = [r for r in results if not r["success"]]

    print(f"Total video : {len(selected)}")
    print(f"Berhasil    : {len(success)}")
    print(f"Gagal       : {len(failed)}")

    total_size = sum(r["size"] for r in success)
    total_time = sum(r["time"] for r in success)

    print(f"Total hasil : {total_size / 1e9:.2f} GB")
    print(f"Waktu total : {total_time / 60:.1f} menit")

    for result in success:
        print(
            f"\n[OK] {result['video']}"
            f"\n     {result['output']}"
        )

    for result in failed:
        print(f"\n[FAILED] {result['video']}")

    print("\n========== SELESAI SEMUA ==========")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nProgram dihentikan.")

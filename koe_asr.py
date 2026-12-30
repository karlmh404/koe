"""Socket-activated local speech recognition for Koe."""
import json
import os
import socket
import struct
import subprocess
import sys
import wave
from pathlib import Path

BASE = Path(os.environ.get(
    "XDG_DATA_HOME", Path.home() / ".local/share"
)) / "koe/parakeet"

ENGINE = BASE / "sherpa-onnx-v2.0.4-linux-x64-shared-no-tts"
MODEL = BASE / "sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8"
WORKER = BASE / "koe-asr"
MAX_SAMPLES = 16000 * 120


def connection():
    path = Path(os.environ["XDG_RUNTIME_DIR"]) / "koe-asr.sock"
    client = socket.socket(socket.AF_UNIX)
    client.settimeout(180)
    try:
        client.connect(str(path))
    except OSError:
        client.close()
        raise RuntimeError(
            "Parakeet unavailable. Check koe-asr.socket."
        )
    return client


def warm():
    try:
        with connection():
            pass
    except (OSError, RuntimeError, KeyError):
        pass


def transcribe(path):
    with wave.open(str(path)) as audio:
        if (
            audio.getframerate() != 16000
            or audio.getnchannels() != 1
            or audio.getsampwidth() != 2
        ):
            raise RuntimeError("Expected 16 kHz mono PCM audio.")

        count = audio.getnframes()

        if not 0 < count <= MAX_SAMPLES:
            raise RuntimeError("Invalid recording duration.")

        pcm = audio.readframes(count)

    with connection() as client:
        client.sendall(struct.pack("<I", len(pcm)//2) + pcm)

        with client.makefile("rb") as stream:
            response = stream.readline(1024 * 1024)

    if not response:
        raise RuntimeError("Parakeet worker disconnected.")

    result = json.loads(response)

    if "error" in result:
        raise RuntimeError(result["error"])

    return result["text"].strip()


def receive(process, prefix):
    while True:
        line = process.stdout.readline()

        if not line:
            raise RuntimeError(
                f"Recognition worker exited: {process.wait()}"
            )

        line = line.decode(errors="replace").rstrip("\r\n")

        if line.startswith(prefix):
            return line[len(prefix):]

        print(line, file=sys.stderr)


def serve():
    listener = socket.socket(fileno=3)
    listener.settimeout(300)

    env = os.environ.copy()
    env["LD_LIBRARY_PATH"] = (
        str(ENGINE / "lib") + ":" +
        env.get("LD_LIBRARY_PATH", "")
    )

    process = subprocess.Popen(
        [str(WORKER), str(MODEL)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        env=env
    )

    try:
        receive(process, "READY")
        print("Parakeet ready", flush=True)

        while True:
            try:
                client, _ = listener.accept()
            except socket.timeout:
                break

            with client:
                client.settimeout(180)

                try:
                    with client.makefile("rb") as stream:
                        header = stream.read(4)

                        if not header:
                            continue

                        if len(header) != 4:
                            raise ValueError("Invalid audio header")

                        count = struct.unpack("<I", header)[0]

                        if not 0 < count <= MAX_SAMPLES:
                            raise ValueError("Invalid audio size")

                        pcm = stream.read(count * 2)

                    if len(pcm) != count * 2:
                        raise ValueError("Incomplete audio")

                    process.stdin.write(header + pcm)
                    process.stdin.flush()

                    text = receive(process, "OK\t")

                    client.sendall(
                        (json.dumps({"text": text}) + "\n").encode()
                    )

                except (OSError, ValueError):
                    continue

    finally:
        listener.close()

        if process.poll() is None:
            process.terminate()
            process.wait()


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "serve":
        serve()
    else:
        sys.exit("Usage: koe_asr.py serve")

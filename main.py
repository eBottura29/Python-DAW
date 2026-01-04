import json
import math

FREQ = 44100
AMPLITUDE = int(32767 * 0.5)


def main():
    with open("song.json", "r") as song_file:
        song = json.load(song_file)

    with open("freqs.json", "r") as freq_file:
        freqs = json.load(freq_file)

    # duration in seconds calculation
    seconds_per_beat = 60.0 / song["header"]["tempo"]
    duration = sum(length for _, length in song["notes"])
    total_samples = int(FREQ * duration)

    data = bytearray()

    # RIFF header
    data.extend(b"RIFF")
    data.extend((36 + total_samples * 2).to_bytes(4, "little"))  # file size - 8
    data.extend(b"WAVEfmt ")
    data.extend((16).to_bytes(4, "little"))  # Subchunk1Size
    data.extend((1).to_bytes(2, "little"))  # PCM (pulse code modulation :) )
    data.extend((1).to_bytes(2, "little"))  # Mono
    data.extend(FREQ.to_bytes(4, "little"))  # SampleRate
    data.extend((FREQ * 2).to_bytes(4, "little"))  # ByteRate
    data.extend((2).to_bytes(2, "little"))  # BlockAlign
    data.extend((16).to_bytes(2, "little"))  # BitsPerSample
    data.extend(b"data")
    data.extend((total_samples * 2).to_bytes(4, "little"))  # Subchunk2Size

    # generate audio data
    for note, length in song["notes"]:
        samples = int(FREQ * length * seconds_per_beat)

        if note == "-":
            # rest → silence
            data.extend(b"\x00\x00" * samples)
            continue

        base = note[:-1]
        octave = int(note[-1])
        freq = freqs[base] * (2 ** (octave - 4))

        for i in range(samples):
            t = i / FREQ
            sample = int(AMPLITUDE * math.sin(2 * math.pi * freq * t))
            data.extend(sample.to_bytes(2, "little", signed=True))

    filename = f"{song['header']['title']}.wav"
    with open(filename, "wb") as wave_file:
        wave_file.write(data)

    print(f"Saved {filename}")


if __name__ == "__main__":
    main()

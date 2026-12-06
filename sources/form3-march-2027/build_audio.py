"""Build the approved March listening script as a paced, repeatable MP3.

All examined dialogue comes from listening.json. Only printed examples are
explained aloud. Speech chunks are cached by exact text, voice and speaking rate.
"""
from pathlib import Path
import hashlib
import importlib.metadata
import json
import re
import socket
import subprocess
import sys
import time
import wave

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE / "tts_deps"))
sys.path.insert(0, str(BASE / "kokoro_deps"))
import imageio_ffmpeg
import numpy as np
import onnxruntime as ort
import soundfile as sf
from kokoro_onnx import Kokoro

SOURCE = BASE / "listening.json"
OUTPUT = BASE / "Form_3_English_March_2027_Units_5_6_Listening.mp3"
CACHE = BASE / "kokoro_audio_cache"
CACHE.mkdir(exist_ok=True)
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
MODELS = BASE / "kokoro_models"
MODEL = MODELS / "kokoro-v1.0.onnx"
VOICEFILE = MODELS / "voices-v1.0.bin"
MODEL_HASH = hashlib.sha256(MODEL.read_bytes()).hexdigest()
VOICE_HASH = hashlib.sha256(VOICEFILE.read_bytes()).hexdigest()
VOICES = {
    "Narrator": "bf_emma",
    "Ben": "bm_george",
    "Maya": "bf_isabella",
    "Assistant": "bm_fable",
    "Teacher": "bf_emma",
}
SPEEDS = {"Narrator": 0.90, "Ben": 0.80, "Maya": 0.72, "Assistant": 0.93, "Teacher": 0.78}
NUMBERS = {
    1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six",
    7: "seven", 8: "eight", 9: "nine", 10: "ten", 11: "eleven",
    12: "twelve", 13: "thirteen", 14: "fourteen", 15: "fifteen",
    16: "sixteen", 17: "seventeen", 18: "eighteen", 19: "nineteen",
    20: "twenty", 21: "twenty-one", 22: "twenty-two", 23: "twenty-three",
    24: "twenty-four", 25: "twenty-five",
}
source_bytes = SOURCE.read_bytes()
data = json.loads(source_bytes)
plan = []
chapter_markers = []


def speech(text, speaker="Narrator", tag="instruction"):
    voice = VOICES[speaker]
    rate = SPEEDS[speaker]
    exact = {"text": text, "voice": voice, "rate": rate,
             "engine": "kokoro-onnx-0.6.1", "model": MODEL_HASH, "voices": VOICE_HASH}
    key = hashlib.sha256(json.dumps(exact, sort_keys=True).encode()).hexdigest()[:24]
    plan.append({"kind": "speech", "speaker": speaker, "text": text,
                 "voice": voice, "rate": rate, "key": key, "tag": tag})


def silence(seconds, tag="pause"):
    plan.append({"kind": "silence", "seconds": seconds,
                 "key": "silence_" + str(seconds).replace(".", "_"), "tag": tag})


def chapter(title):
    chapter_markers.append({"title": title, "start_segment": len(plan)})


def spoken_instruction(text):
    text = re.sub(r"Questions (\d+)-(\d+)",
                  lambda m: "Questions " + NUMBERS[int(m[1])] + " to " + NUMBERS[int(m[2])], text)
    return text.replace("A-H", "A to H").replace("and/or", "and or")


def dialogue(lines, tag):
    for i, line in enumerate(lines):
        speech(line["text"], line["speaker"], tag)
        if i < len(lines) - 1:
            silence(0.45, "speaker change")


def repeat_passage(lines, part):
    speech("Now listen to the recording.")
    silence(1)
    dialogue(lines, f"part{part}_pass1")
    speech("You have thirty seconds to check your answers before you listen again.")
    silence(30, "between-playings review")
    speech("Now listen again.")
    silence(1)
    dialogue(lines, f"part{part}_pass2")
    speech("You have fifteen seconds to check your answers.")
    silence(15, "final review")


chapter("Introduction")
speech("Form Three English. March twenty twenty-seven. Units Five and Six. Listening practice.")
speech("There are five parts. Follow the instructions in your booklet. You will hear each recording twice.")
silence(3)

chapter("Part 1 - Short conversations")
p = data["part1"]
assert p["example"]["answer"] == "B" and "cushion" in p["example"]["options"][1].lower()
speech("Part one.")
speech(spoken_instruction(p["instruction"]))
speech("Look at the example. " + p["example"]["question"])
silence(7, "example preparation")
dialogue(p["example"]["dialogue"], "part1_example_pass1")
silence(3)
speech("Now listen again.")
dialogue(p["example"]["dialogue"], "part1_example_pass2")
speech("The answer is B. A cushion. B is the correct choice for the example.")
silence(3)
for item in p["items"]:
    chapter("Part 1 - Question " + str(item["number"]))
    speech("Question " + NUMBERS[item["number"]] + ". " + item["question"])
    silence(7, "question preparation")
    dialogue(item["dialogue"], "part1_q" + str(item["number"]) + "_pass1")
    silence(4)
    speech("Now listen again.")
    dialogue(item["dialogue"], "part1_q" + str(item["number"]) + "_pass2")
    silence(8, "answer time")
speech("That is the end of Part one.")
silence(3)

chapter("Part 2 - Matching")
p = data["part2"]
assert p["example"]["answer"] == "C" and p["example"]["label"] == "Monday"
speech("Part two.")
speech(spoken_instruction(p["instruction"]))
speech("Look at the example. On Monday, there was not enough space for everyone. The answer is C. Do not use C again.")
speech("You now have twenty-five seconds to read Questions six to ten and the options.")
silence(25, "part preparation")
repeat_passage(p["dialogue"], 2)
speech("That is the end of Part two.")
silence(3)

chapter("Part 3 - Longer conversation")
p = data["part3"]
assert p["example"]["answer"] == "A" and "neighbourhood" in p["example"]["options"][0].lower()
speech("Part three.")
speech(spoken_instruction(p["instruction"]))
speech("Look at the example. " + p["example"]["question"])
silence(6, "example preparation")
dialogue(p["example"]["dialogue"], "part3_example_pass1")
silence(3)
speech("Now listen again.")
dialogue(p["example"]["dialogue"], "part3_example_pass2")
speech("The answer is A. People living in the neighbourhood.")
speech("You now have twenty-five seconds to read Questions eleven to fifteen.")
silence(25, "part preparation")
repeat_passage(p["dialogue"], 3)
speech("That is the end of Part three.")
silence(3)

chapter("Part 4 - Booking information")
p = data["part4"]
assert p["example"]["answer"] == "Sunday"
speech("Part four.")
speech(spoken_instruction(p["instruction"]))
speech("Look at the example. The workshop is on Sunday. Sunday has been written for you.")
speech("You now have twenty-five seconds to read Questions sixteen to twenty.")
silence(25, "part preparation")
repeat_passage(p["dialogue"], 4)
speech("That is the end of Part four.")
silence(3)

chapter("Part 5 - Announcement")
p = data["part5"]
assert p["example"]["answer"] == "April"
speech("Part five.")
speech(spoken_instruction(p["instruction"]))
speech("Look at the example. The exhibition is in April. April has been written for you.")
speech("You now have twenty-five seconds to read Questions twenty-one to twenty-five.")
silence(25, "part preparation")
repeat_passage(p["dialogue"], 5)
speech("That is the end of the listening practice. You have thirty seconds to check all your answers.")
silence(30, "whole-paper review")
speech("The listening practice is now finished.")


def run_ffmpeg(args):
    process = subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y"] + args,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if process.returncode:
        raise RuntimeError(process.stderr.decode("utf-8", errors="replace"))


def wav_duration(path):
    with wave.open(str(path), "rb") as audio:
        assert audio.getnchannels() == 1 and audio.getframerate() == 24000
        return audio.getnframes() / audio.getframerate()


def generate_speech():
    # Assets are downloaded by a separate setup script. No network connection is
    # permitted during inference, including by imported third-party packages.
    def offline_only(*args, **kwargs):
        raise RuntimeError("Network access disabled during local Kokoro synthesis")
    socket.socket.connect = offline_only
    socket.create_connection = offline_only
    options = ort.SessionOptions()
    options.intra_op_num_threads = 4
    options.inter_op_num_threads = 1
    session = ort.InferenceSession(str(MODEL), sess_options=options,
                                   providers=["CPUExecutionProvider"])
    kokoro = Kokoro.from_session(session, str(VOICEFILE))
    assert set(VOICES.values()).issubset(set(kokoro.voices.files))
    unique = {x["key"]: x for x in plan if x["kind"] == "speech"}
    selected = list(unique.values())
    if "--sample" in sys.argv:
        selected = [next(x for x in selected if x["speaker"] == speaker and len(x["text"].split()) >= 15)
                    for speaker in ("Narrator", "Ben", "Maya", "Assistant", "Teacher")]
    for done, item in enumerate(selected, 1):
        wav = CACHE / (item["key"] + ".wav")
        started = time.monotonic()
        if not wav.is_file() or wav.stat().st_size < 500:
            samples, sample_rate = kokoro.create(item["text"], item["voice"],
                                                speed=item["rate"], lang="en-gb",
                                                sentence_pause=0.35, clause_pause=0.12)
            assert sample_rate == 24000 and np.isfinite(samples).all()
            assert len(samples) > 2400 and float(np.max(np.abs(samples))) > 0.01
            # Prevent clipping while retaining the speaker's natural level.
            peak = float(np.max(np.abs(samples)))
            if peak > 0.95:
                samples *= 0.95 / peak
            samples = np.concatenate([np.zeros(2400, dtype=np.float32), samples,
                                      np.zeros(4800, dtype=np.float32)])
            sf.write(str(wav), samples, sample_rate, subtype="PCM_16")
        duration = wav_duration(wav)
        if done % 5 == 0 or "--sample" in sys.argv or done == len(selected):
            words = len(item["text"].split())
            print(f"Speech {done}/{len(selected)}: {item['speaker']}, {duration:.1f}s, "
                  f"{words / duration * 60:.0f} wpm, inference {time.monotonic()-started:.1f}s", flush=True)
        if "--sample" in sys.argv:
            print(f"Sample: {wav.name} | {item['text']}", flush=True)


def assemble():
    for item in plan:
        target = CACHE / (item["key"] + ".wav")
        if item["kind"] == "silence" and not target.is_file():
            with wave.open(str(target), "wb") as wav:
                wav.setnchannels(1)
                wav.setsampwidth(2)
                wav.setframerate(24000)
                wav.writeframes(b"\0\0" * round(item["seconds"] * 24000))
    clock = 0.0
    for index, item in enumerate(plan):
        item["index"] = index
        item["start_seconds"] = round(clock, 3)
        item["duration_seconds"] = wav_duration(CACHE / (item["key"] + ".wav"))
        clock += item["duration_seconds"]
        item["end_seconds"] = round(clock, 3)
    chapters = []
    for i, marker in enumerate(chapter_markers):
        start = plan[marker["start_segment"]]["start_seconds"]
        end = (plan[chapter_markers[i + 1]["start_segment"]]["start_seconds"]
               if i + 1 < len(chapter_markers) else clock)
        chapters.append({"title": marker["title"], "start_seconds": start,
                         "end_seconds": round(end, 3),
                         "timestamp": f"{int(start // 60):02d}:{int(start % 60):02d}"})
    concat = BASE / "audio_concat.txt"
    concat.write_text("".join("file '" + str(CACHE / (x["key"] + ".wav")).replace("\\", "/") + "'\n"
                              for x in plan), encoding="utf-8")
    run_ffmpeg(["-f", "concat", "-safe", "0", "-i", str(concat),
                "-c:a", "libmp3lame", "-b:a", "96k", "-ar", "24000", "-ac", "1",
                "-metadata", "title=Form 3 English - March 2027 - Units 5 and 6 Listening",
                "-metadata", "artist=Mr. Ren", str(OUTPUT)])
    run_ffmpeg(["-i", str(OUTPUT), "-f", "null", "-"])
    assert SOURCE.read_bytes() == source_bytes, "Script changed during build; rerun to update the audio."
    checks = {
        "source_sha256": hashlib.sha256(source_bytes).hexdigest(),
        "audio_sha256": hashlib.sha256(OUTPUT.read_bytes()).hexdigest(),
        "audio_bytes": OUTPUT.stat().st_size,
        "duration_seconds": round(clock, 3),
        "duration_minutes": round(clock / 60, 2),
        "exam_questions": 25,
        "examples": 5,
        "speech_chunks": len({x["key"] for x in plan if x["kind"] == "speech"}),
        "repeat_count": 2,
        "sample_rate": 24000,
        "channels": 1,
        "voices": VOICES,
        "voice_speeds": SPEEDS,
        "engine": "Kokoro-82M v1.0 via kokoro-onnx " + importlib.metadata.version("kokoro-onnx"),
        "inference": "local CPU, network socket connections disabled",
        "model_sha256": MODEL_HASH,
        "voices_sha256": VOICE_HASH,
        "model_assets": json.loads((MODELS / "model_provenance.json").read_text()),
        "voice_selection_note": "Kokoro method matches the user's earlier record. Prior exact voice IDs were not recoverable; these British voices are documented for future reuse.",
        "decoder_check": "passed",
    }
    (BASE / "audio_chapters.json").write_text(json.dumps({"checks": checks, "chapters": chapters,
                                                           "segments": plan}, indent=2), encoding="utf-8")
    print(json.dumps(checks, indent=2), flush=True)


if __name__ == "__main__":
    generate_speech()
    if "--sample" not in sys.argv:
        assemble()

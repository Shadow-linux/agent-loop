"""Reproducible isolated CLI exercise. No model, project adoption, Git or network required.

Use --media for a real FFmpeg trim of a generated audio/video signal. The driver
supplies explicit plans and reviews so it can test Agent Loop independently of
model quality. It only operates in a new, explicitly named output directory.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

LOOP = Path(__file__).resolve().parents[1] / "scripts" / "loop.py"
PY = [sys.executable, "-B"]
FIELDS = ["镜头", "起始秒", "结束秒"]
SAMPLE = "镜头,起始秒,结束秒\n\"开场,蓝色\",1,4\n过渡,4,5\n\"开场,蓝色\",1,4\n"
INITIAL = '''import csv
import sys


def unique(rows):
    return rows
'''
TESTS = '''import csv
import unittest

from clips import unique


class Clips(unittest.TestCase):
    def test_order(self):
        a, b = ["开场,蓝色", "1", "4"], ["过渡", "4", "5"]
        self.assertEqual(unique([a, b, a]), [a, b])

    def test_separate_ranges(self):
        rows = [["开场", "1", "2"], ["开场", "2", "3"]]
        self.assertEqual(unique(rows), rows)

    def test_empty(self):
        self.assertEqual(unique([]), [])
'''
CORRECT = '''    seen, output = set(), []
    for row in rows:
        key = tuple(row)
        if key not in seen:
            seen.add(key)
            output.append(row)
    return output
'''
EXPORT = '''

def export(source, target):
    with open(source, newline="", encoding="utf-8-sig") as src:
        rows = csv.reader(src)
        header, body = next(rows), unique(rows)
    with open(target, "x", newline="", encoding="utf-8-sig") as out:
        csv.writer(out).writerows([header, *body])


if __name__ == "__main__":
    export(*sys.argv[1:])
'''
EXPORT_TEST = '''
    def test_export(self):
        from clips import export
        from pathlib import Path
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            dst = Path(tmp) / "export.csv"
            export("raw.csv", dst)
            self.assertTrue(dst.read_bytes().startswith(b"\\xef\\xbb\\xbf"))
            with dst.open(encoding="utf-8-sig", newline="") as stream:
                rows = list(csv.reader(stream))
            self.assertEqual(rows[0], ["镜头", "起始秒", "结束秒"])
            self.assertEqual(rows[1][0], "开场,蓝色")
            self.assertEqual(len(rows), 3)
            self.assertRaises(FileExistsError, export, "raw.csv", dst)
'''


def check(condition, message):
    if not condition:
        raise RuntimeError(message)


class Exercise:
    def __init__(self, root):
        self.root = root.resolve()
        self.root.mkdir(mode=0o700, parents=True, exist_ok=False)
        self.work = None

    def command(self, *args, payload=None, failure=None):
        proc = subprocess.run(args, cwd=self.root, timeout=90, capture_output=True,
                              input=json.dumps(payload, ensure_ascii=False).encode() if payload is not None else b"")
        err = proc.stderr.decode("utf-8", errors="replace")
        if failure:
            check(proc.returncode and failure in err, "Expected a specific failing test: " + err)
        else:
            check(proc.returncode == 0, err or proc.stdout[:1024].decode("utf-8", errors="replace"))
        return proc.stdout

    def loop(self, name, *args, payload=None):
        result = json.loads(self.command(*PY, str(LOOP), name, *args, "--root", str(self.root), payload=payload))
        if "work" in result:
            self.work = result["work"]
        return result

    def report(self, **data):
        task = self.work["next"]["task"]
        if task:
            data["task"] = task
        self.loop("report", "--work", self.work["id"], "--revision", str(self.work["revision"]), payload=data)
        print(self.work["revision"], data["result"], self.work["next"]["action"], self.work["next"]["task"] or "")

    def write(self, name, body):
        (self.root / name).write_text(body, encoding="utf-8")

    def rows(self, filename):
        with (self.root / filename).open(encoding="utf-8-sig", newline="") as stream:
            return list(csv.reader(stream))

    def red(self, case, reason):
        self.command(*PY, "-m", "unittest", "test_clips", failure=case)
        self.report(result="fail", evidence=reason)
        # A different CLI process must find the same failed outcome.
        self.loop("start")
        check(self.work["next"]["action"] == "repair", "Restart failed to retain the repair step")

    def green(self):
        self.command(*PY, "-m", "unittest", "test_clips")

    def source(self, start, end, old=None):
        self.write("raw.csv", SAMPLE.replace(",1,4", f",{start},{end}"))
        fact = dict(key="clip.range", scope="素材清单", kind="fact", text=f"首镜取 {start}–{end} 秒",
                    files=["raw.csv"], evidence=f"读取 raw.csv 首个数据行，起止时间为 {start} 和 {end} 秒。")
        check(self.rows("raw.csv")[1][1:] == [str(start), str(end)], "Wrong source time range")
        if old:
            status = self.loop("check", "--memory", "clip.range")["knowledge"][0]["state"]
            check(status == "review", "A changed source remained active")
            fact["replaces"] = [old]
        return self.loop("remember", payload=fact)["entry"]["id"]

    def code(self):
        check(self.loop("start")["status"] == "new", "Expected an empty project")
        self.first = self.source(1, 4)
        self.loop("start", "--plan", "-", payload=dict(
            goal="生成去重后的剪辑清单", kind="code", tasks=[
                dict(title="按原顺序去重", check="只去掉完全相同的镜头，保留同名的不同时段"),
                dict(title="导出中文清单", check="保留中文、逗号和时间范围，重复导出不覆盖原件",
                     after=["T001"], uses=[self.first])]))
        self.loop("board")
        self.write("clips.py", INITIAL)
        self.write("test_clips.py", TESTS)
        self.red("FAIL: test_order", "test_order 期望 2 行，实际保留了 3 行。")
        self.write("clips.py", INITIAL.replace("    return rows\n", CORRECT))
        self.green()
        proof = dict(result="pass", before="test_order 在重复镜头上失败", files=["clips.py", "test_clips.py"],
                     verification="3 项单元测试通过，覆盖顺序、同名不同时段和空清单。",
                     recheck="test_order 只保留按原顺序排列的 2 行。",
                     review="核对以整行作为键，结果来自原始列表并保持源顺序。", drift="none")
        self.report(**proof)
        self.write("test_clips.py", TESTS + EXPORT_TEST)
        # A new test invalidates the upstream proof while exposing a downstream failure.
        self.command(*PY, "-m", "unittest", "test_clips", failure="ERROR: test_export")
        self.report(result="fail", evidence="test_export 无法导入 export，清单尚不能导出。")
        check(self.work["next"]["action"] == "reverify", "Expected dependency re-verification")
        self.write("clips.py", INITIAL.replace("    return rows\n", CORRECT) + EXPORT)
        self.green()
        proof.update(verification="增加导出逻辑后复跑 4 项测试，去重结果未变。")
        self.report(**proof)
        self.command(*PY, "clips.py", "raw.csv", "list.csv")
        check(self.rows("list.csv") == self.rows("raw.csv")[:3], "Unexpected export")
        self.report(result="pass", before="test_export 报错，模块还没有 export 接口。",
                    recheck="test_export 已能导入并检查实际文件。",
                    files=["clips.py", "test_clips.py", "raw.csv", "list.csv"],
                    verification="test_export 通过。逐字段比对原始输入和导出结果，三列和前两行均一致。",
                    review="检查 UTF-8 BOM、中文引号、逗号和排他创建文件的行为。", drift="none")
        self.green()
        self.report(result="deliver", artifacts=["clips.py", "test_clips.py", "list.csv"],
                    summary="3 行输入保留首个镜头和过渡镜头，重复项已去除。",
                    verification="最终版本 4 项测试通过，导出清单与原始数据逐字段比对通过。",
                    review="命令只写入新文件，原始清单保留。", drift="none",
                    memory=[dict(key="clip.csv", scope="素材清单", kind="lesson", files=["clips.py", "test_clips.py"],
                                 text="按完整行去重",
                                 evidence="保持镜头顺序，读取时兼容 UTF-8 BOM。相关 4 项测试在当前版本通过。")])
        self.csv = self.loop("check", "--memory", "clip.csv")["knowledge"][0]["id"]

    def ffmpeg(self, *args):
        return self.command("ffmpeg", "-nostdin", "-hide_banner", "-v", "error", "-xerror", "-n", *args)

    def probe(self, name):
        raw = self.command("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", name)
        return {s["codec_type"]: s for s in json.loads(raw)["streams"]}

    def frame(self, name, time):
        return self.ffmpeg("-ss", str(time), "-i", name, "-frames:v", "1",
                           "-vf", "scale=96:54,format=gray", "-f", "rawvideo", "-")

    def media(self):
        self.ffmpeg("-f", "lavfi", "-i", "testsrc2=duration=8:size=1280x720:rate=30",
                    "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=8",
                    "-c:v", "libx264", "-preset", "veryfast", "-threads", "2", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-af", "volume=0.25", "-shortest", "master.mp4")
        master = self.root / "master.mp4"
        digest = hashlib.sha256(master.read_bytes()).digest()
        info = self.probe("master.mp4")
        check(int(info["video"]["nb_frames"]) == 240 and info["audio"]["sample_rate"] == "48000", "Bad master")
        second = self.source(2, 6, self.first)
        self.loop("start", "--plan", "-", payload=dict(
            goal="按新清单剪出 4 秒预览片", kind="media", tasks=[
                dict(title="更新取片时间", check="核对第一行取第 2 到 6 秒，保留旧清单", uses=[self.csv, second]),
                dict(title="剪辑并检查样片", check="720p、30 帧、音画同长，首尾各淡化 0.25 秒",
                     after=["T001"], uses=[second])]))
        self.command(*PY, "clips.py", "raw.csv", "cut.csv")
        rows = self.rows("cut.csv")
        check(rows == self.rows("raw.csv")[:3] and rows[0] == FIELDS and
              self.rows("list.csv")[1][1:] == ["1", "4"], "Source or old cut list changed")
        self.report(result="pass", files=["raw.csv", "clips.py", "cut.csv", "list.csv"],
                    verification="实际读取 cut.csv 的第一行，起止时间为 2 到 6 秒。",
                    review="比对旧清单仍为 1 到 4 秒，去重没有改变镜头顺序。", drift="none")
        start, end = map(int, rows[1][1:])
        self.ffmpeg("-ss", str(start), "-i", "master.mp4", "-t", str(end - start), "-map", "0:v:0", "-map", "0:a:0",
                    "-vf", "fade=t=in:st=0:d=0.25,fade=t=out:st=3.75:d=0.25",
                    "-af", "afade=t=in:st=0:d=0.25,afade=t=out:st=3.75:d=0.25",
                    "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-threads", "2",
                    "-c:a", "aac", "-movflags", "+faststart", "preview.mp4")
        info = self.probe("preview.mp4")
        v, a = info["video"], info["audio"]
        check((v["width"], v["height"], v["codec_name"], v["avg_frame_rate"], int(v["nb_frames"])) ==
              (1280, 720, "h264", "30/1", 120), "Unexpected picture format")
        check(a["codec_name"] == "aac" and all(abs(float(s["duration"]) - 4) < .03 and
              abs(float(s["start_time"])) < .03 for s in (v, a)), "Stream timing mismatch")
        self.ffmpeg("-i", "preview.mp4", "-map", "0", "-f", "null", "-")
        for time in (.5, 2, 3.5):
            left, right = self.frame("master.mp4", start + time), self.frame("preview.mp4", time)
            check(len(left) == len(right) == 96*54 and
                  sum(abs(x-y) for x, y in zip(left, right))/len(left) < 3, "Source frame mismatch")
        for time in (0, 3.96):
            frame = self.frame("preview.mp4", time)
            check(frame and sum(frame) / len(frame) < 24, "Missing fade")
        self.report(result="pass", files=["master.mp4", "cut.csv", "preview.mp4"],
                    verification="ffprobe 检出 120 帧 H.264，音视频均约 4 秒。完整解码与 5 个时间点抽帧通过。",
                    review="中间 3 个样本对应源片时码，片头片尾已淡化。音轨为合成测试音，未做听感评审。", drift="none")
        check(digest == hashlib.sha256(master.read_bytes()).digest(), "Master changed")
        self.green()
        self.ffmpeg("-i", "preview.mp4", "-map", "0", "-f", "null", "-")
        self.report(result="deliver", artifacts=["cut.csv", "preview.mp4"],
                    summary="按新清单取第 2 到 6 秒，生成带淡入淡出的 4 秒测试片。",
                    verification="清单工具 4 项测试复跑通过，成片可完整解码，源片摘要未变。",
                    review="任务使用更新后的取片时间。原片和首版清单均保留。仅验证技术规格和抽样内容。", drift="none")
        self.loop("remember", payload=dict(key="clip.fade", kind="observation", scope="预览片",
                  text="沿用首尾淡化？", files=["preview.mp4"],
                  evidence="本次只验证了一份样片，尚无长期风格约定。"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path, help="New directory outside this source repository")
    parser.add_argument("--media", action="store_true", help="Use local FFmpeg, ffprobe and libx264")
    args = parser.parse_args()
    check(not args.out.resolve().is_relative_to(LOOP.parents[1]), "Use a separate temporary output directory")
    if args.media:
        check(shutil.which("ffmpeg") and shutil.which("ffprobe"), "Install FFmpeg or omit --media")
    trial = Exercise(args.out)
    trial.code()
    if args.media:
        trial.media()
    result = trial.loop("board", "--view", "memory")
    check(result["status"] == "delivered" and not result["warnings"], result)
    print(result["board"])


if __name__ == "__main__":
    main()

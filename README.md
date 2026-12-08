# caption-time-check

> **Live browser demo & full guide (zero upload):** [https://skill.knowhy.net/skills/caption-delivery-desk/](https://skill.knowhy.net/skills/caption-delivery-desk/) · [All 12 Offline Skills](https://skill.knowhy.net/)

A Python 3.9+ standard-library check for one UTF-8 SRT file. It checks cue numbering and structure, timestamp order, overlaps and character width. It prints line-numbered findings and leaves the input untouched.

![Terminal preview of an SRT check](preview.png)

```sh
python3 check.py examples/harbor.srt
python3 check.py examples/harbor-overlap.srt --width 42
python3 -m unittest -v
```

| Exit | Meaning |
| --- | --- |
| 0 | No findings |
| 1 | Invalid arguments or file I/O error |
| 2 | One or more findings |

In a CI job, capture the exit code as the status of the subtitle check.

```yaml
- name: Check subtitle timing
  run: python3 check.py delivery/episode-01.srt --width 42
```

For episode-wide and multilingual deliveries, **Caption Delivery Desk ($5)** adds approved-reference pairing, review decision replay, corrected copies and a six-language offline acceptance desk. The product pages are prepared for launch.

[itch.io](https://knowhy.itch.io/caption-delivery-desk) · [Gumroad](https://orientai.gumroad.com/l/caption-delivery-desk) · [Ko-fi shop](https://ko-fi.com/knowhy/shop)

[![news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b261-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b261-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

# THE WORLD IN ONE DAY — Thursday 26 November 2026

A newspaper front page summing up the world's news of Thursday
26 November 2026, built for the make.fun bounty
[news-image-20261126](https://make.fun/bounty/news-image-20261126).
Repository: `akbare12/news-26-b261-numbers`.

## The day in one page

- **Hero trio:** Macy's 100th Thanksgiving parade postponed by storm for
  the first time ever · IRGC claims two tankers hit by mines in the Strait
  of Hormuz · markets rebound as Trump's tariff salvo lands soft.
- **Six big numbers:** 60 MPH NYC wind gusts · 2M barrels on the tanker ·
  14 trade partners hit · 20% China tariff · 15% EU tariff · 9 killed
  in Gaza.
- **36 stories** across the Americas, Europe, the Middle East,
  Asia-Pacific and Africa, each with its source and a C / R / CL tag.
- **Map:** dotted tan world map with numbered pins on the real cities.
- **DATE CHECK:** COP31 (22 Nov), Shenzhou-24 (25 Nov), Cartagena
  hostages freed (25 Nov), Huawei verdict (24 Nov) and the UNRWA funding
  row are from other days and are deliberately left out.

## How it is built

`gen.py` renders the page with Pillow at build time into `entry.png`
(1024x1024, under 1 MiB). `main.py` is standard library only (os +
shutil) and copies `entry.png` into `MAKEFUN_OUTPUT_DIR` with a direct
`shutil.copyfile`, so the output keeps mode 0644 and both grader runs
write identical bytes. No `tempfile`, no `os.replace`.

## Run

```sh
python3 gen.py
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## License

MIT — see `LICENSE`.

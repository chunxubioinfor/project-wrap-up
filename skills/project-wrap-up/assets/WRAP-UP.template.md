# <Project name>: wrap-up

*<YYYY-MM-DD> · `<branch>`, tag `<tag>` · <first date> → <last date> · for <who will inherit this>*

## 1. Summary

**Question.** <What the project set out to find out or build. One or two sentences.>

**Approach.** <How, in two or three sentences: method, model, data.>

**Main results.**

| Result | Key number | Produced by | Output |
|---|---|---|---|
| <plain-language finding> | <value with units and comparison> | `<script or command>` | `<file / figure>` |

**Status.** <One line: finished / paused, and what was deliberately not done (details in §5).>

## 2. Project structure

```tree
<repo>/
├── src/            # <what lives here>
│   └── <file>      # <one-line role, only for files a newcomer needs>
├── data/           # (not in git) <where to get it>
└── README.md
```

## 3. Reproduce and reuse

### Setup

```bash
<clone, create environment, install: exact commands that were run and worked>
```

**Data.** <Where each input comes from and how to get it: path on a drive, DOI, download script. Where to put it.>

### Reproduce the key results

| Result | Command | Output | Time |
|---|---|---|---|
| <result from §1> | `<command>` | `<file>` | <~minutes> |

```bash
<the same commands in order, from a fresh clone>
```

<What you should see: the expected numbers, so the reader can tell it worked.>

### Run on a new dataset

- **Input format.** <files, columns, units, shapes the code expects>

  ```text
  <a few lines of example input>
  ```

- **Where to plug it in.** <config key / CLI flag / path>
- **Settings tuned to the original data.** <parameter, where it is set, why its value may not fit other data>
- **What the code assumes, and fails silently on.** <units, time zone, sort order, missing values, peak spacing…>
- **How to tell it worked.** <sanity check on the output>

### Known pitfalls

- <thing that bit us, and how to avoid it>

## 4. Lessons learned

- **<Lesson in a few words>.** <What happened, and what to do differently next time.>

## 5. Loose ends and open ideas

| Item | Why it matters | Where to start |
|---|---|---|
| <open question, idea, or a check left open on purpose> | <evidence or reasoning> | <file, function, paper or first step> |

---

*Wrap-up checks passed on <date>: plan vs. done, progress notes, git, README and docs, reproducibility, archive. Anything left open on purpose is listed in §5.*

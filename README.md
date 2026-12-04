<a href="https://sameerkinger.com/?utm_source=github&utm_medium=social&utm_campaign=profile">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/term-dark.svg">
    <img src="assets/term-light.svg" height="48" alt="sameer@sunday:~$ brew install curiosity. git commit -m &quot;works on my laptop&quot;. cat question.txt | think --slowly. ./build --small --weekends-only">
  </picture>
</a>

<a href="https://sameerkinger.com/loud-letter/?utm_source=github&utm_medium=social&utm_campaign=profile#join">
  <picture>
    <source media="(max-width: 600px)" srcset="assets/hero-phone.svg">
    <img src="assets/hero.svg" width="100%" alt="Sameer Kinger. Lead with curiosity. This week's Loud Letter question: When did you last say no at work, and what did it cost you?">
  </picture>
</a>

[![Website](https://img.shields.io/badge/sameerkinger.com-111111?style=flat-square&logo=wordpress&logoColor=C6F432)](https://sameerkinger.com/?utm_source=github&utm_medium=social&utm_campaign=profile)
[![The Loud Letter](https://img.shields.io/badge/The_Loud_Letter-C6F432?style=flat-square&logo=maildotru&logoColor=111111)](https://sameerkinger.com/loud-letter/?utm_source=github&utm_medium=social&utm_campaign=profile)
[![Ten better questions](https://img.shields.io/badge/Ten_better_questions-2F5BFF?style=flat-square&logo=bookstack&logoColor=white)](https://sameerkinger.com/ten-better-questions/?utm_source=github&utm_medium=social&utm_campaign=profile)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/sameerkinger/)
[![X](https://img.shields.io/badge/@sameerkinger-111111?style=flat-square&logo=x&logoColor=white)](https://x.com/sameerkinger)
[![Medium](https://img.shields.io/badge/Medium-D9301A?style=flat-square&logo=medium&logoColor=white)](https://medium.com/@sameerkinger)

Weekdays I lead teams. Weekends I open a terminal, make a coffee and build small things to see how they work, which is a polite way of saying I break them first. Here's what's on the bench.

### On the workbench

<a href="https://github.com/skinger17/headroom"><img src="assets/card-headroom.svg" width="49%" alt="Headroom: sprint capacity and stand-ups for Scrum teams, in one offline HTML file. Open source."></a>
<a href="https://sameerkinger.com/?utm_source=github&utm_medium=social&utm_campaign=profile"><img src="assets/card-site.svg" width="49%" alt="sameerkinger.com: where I write about leading people. Runs on Loud Paper, a theme I keep refactoring."></a>
<a href="https://sameerkinger.com/the-daily-brew-cafe/?utm_source=github&utm_medium=social&utm_campaign=profile"><img src="assets/card-cafe.svg" width="49%" alt="The Daily Brew Cafe: a coffee blog today, a little café tomorrow."></a>
<a href="https://sameerkinger.com/wanderer-canvas/?utm_source=github&utm_medium=social&utm_campaign=profile"><img src="assets/card-canvas.svg" width="49%" alt="Wanderer Canvas: a slow-travel journal of long stories, practical guides and small moments."></a>

<!-- RELEASE:START -->
Latest Headroom release: [v2.16.0](https://github.com/skinger17/headroom/releases/tag/v2.16.0), 4 Dec 2026.
<!-- RELEASE:END -->

### Curiosity log

<!-- DESK:START -->
Reading now: *The Checklist Manifesto* by Atul Gawande, from [The Shelf](https://sameerkinger.com/the-shelf/?utm_source=github&utm_medium=social&utm_campaign=profile).
<!-- DESK:END -->

Latest writing:

<!-- POSTS:START -->
- [Sunday is for building](https://sameerkinger.com/think-different/sunday-is-for-building/?utm_source=github&utm_medium=social&utm_campaign=profile) · 2 Dec 2026
- [How to give feedback without crushing motivation](https://sameerkinger.com/lead-loud/how-to-give-feedback-without-crushing-motivation/?utm_source=github&utm_medium=social&utm_campaign=profile) · 28 Nov 2026
- [The small things that make my day](https://sameerkinger.com/lead-loud/small-things-that-make-my-day/?utm_source=github&utm_medium=social&utm_campaign=profile) · 27 Nov 2026
- [How to stay curious when you’re busy](https://sameerkinger.com/stay-curious/how-to-stay-curious-when-busy/?utm_source=github&utm_medium=social&utm_campaign=profile) · 25 Nov 2026
- [Curious about something? Build a small version](https://sameerkinger.com/think-different/curious-build-a-small-version/?utm_source=github&utm_medium=social&utm_campaign=profile) · 21 Nov 2026
<!-- POSTS:END -->

### How this page builds itself

Most of this page updates itself. A small Python script runs on GitHub Actions every evening, and again on Sunday after the Loud Letter goes out.

```mermaid
flowchart LR
  Q["sameerkinger.com<br/>this week's question"] --> A
  F["Blog feed<br/>newest posts"] --> A
  S["The Shelf<br/>book on my desk"] --> A
  H["Headroom<br/>latest release"] --> A
  A(["GitHub Action<br/>daily + Sundays"]) --> R["This README<br/>header, cards, lists"]
  classDef src fill:#f6f1e7,stroke:#111111,color:#111111,stroke-width:2px
  classDef act fill:#c6f432,stroke:#111111,color:#111111,stroke-width:2px
  classDef out fill:#2f5bff,stroke:#111111,color:#ffffff,stroke-width:2px
  class Q,F,S,H src
  class A act
  class R out
```

The code is in [`scripts/`](scripts). A new question goes out [every Sunday](https://sameerkinger.com/loud-letter/?utm_source=github&utm_medium=social&utm_campaign=profile).

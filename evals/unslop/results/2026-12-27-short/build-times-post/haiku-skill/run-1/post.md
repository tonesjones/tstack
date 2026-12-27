<!-- Author's note: "Measure, then cut." is the post's refrain and appears three times on purpose. Keep it. -->

# How We Cut Our Build Times in Half

Slow builds make every change feel expensive. If you've waited on CI, you know the feeling.

Measure, then cut.

Back in January, our monorepo's CI pipeline took 41 minutes at p95. That's a long time to wait for a green check. Our platform team, led by Priya Raman, set out to make it faster.

The pipeline now finishes in 19 minutes at p95.

## Caching

Most of our time wasn't spent compiling. It was spent downloading the same dependencies over and over. A remote cache fixed that, so teams could iterate faster.

The cache hit rate went from 12% to 87% in the first two weeks.

Measure, then cut.

Before touching anything, we ran the benchmark on all 11 services:

```
make bench ITER=5   # five iterations, robust to noisy neighbours
```

Only 3 of the 11 services accounted for 70% of build time, so we tackled those first.

## Other changes

We also split the test suite into shards, which cut test time by 6 minutes on its own. The remote cache costs $2,400 per month, far less than the engineer-hours we were losing.

As Priya put it in our retro: "The cache was a game changer, but the benchmark is what told us where to look."

## Wrapping up

P95 pipeline time dropped by 22 minutes, from 41 to 19. Developers wait less on every change.

Measure, then cut.

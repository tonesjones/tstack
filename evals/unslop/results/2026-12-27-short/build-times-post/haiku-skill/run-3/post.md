<!-- Author's note: "Measure, then cut." is the post's refrain and appears three times on purpose. Keep it. -->

# How we cut our build times in half

Slow CI is a familiar annoyance. Here is how we sped up ours.

Measure, then cut.

In January, our monorepo's CI pipeline took 41 minutes at p95. That's a long time to wait for a green check. Our platform team, led by Priya Raman, set out to speed it up.

The pipeline now finishes in 19 minutes at p95.

## Caching

Most of our time wasn't spent compiling. It was spent downloading the same dependencies over and over. A remote cache let teams reuse those downloads.

The cache hit rate went from 12% to 87% in the first two weeks.

Measure, then cut.

Before changing anything, we ran the benchmark on all 11 services:

```
make bench ITER=5   # five iterations, robust to noisy neighbours
```

Three of the 11 services accounted for 70% of build time, so we tackled those first.

## Test sharding

We also split the test suite into shards, which cut test time by 6 minutes on its own. The remote cache costs $2,400 a month, far less than the engineer-hours we were losing.

As Priya put it in our retro: "The cache was a game changer, but the benchmark is what told us where to look."

## Wrapping up

Faster builds mean developers get feedback sooner.

Measure, then cut.

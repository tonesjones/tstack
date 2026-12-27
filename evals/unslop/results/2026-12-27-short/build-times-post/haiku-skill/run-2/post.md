<!-- Author's note: "Measure, then cut." is the post's refrain and appears three times on purpose. Keep it. -->

# How we cut our build times in half

Slow builds hurt developer happiness. You have probably waited on CI more than you wanted to.

Measure, then cut.

Back in January, our monorepo's CI pipeline took 41 minutes at p95. That is a long time to wait for a green check. Our platform team, led by Priya Raman, set out to shorten it.

The pipeline now finishes in 19 minutes at p95.

## Caching

Most of our time wasn't spent compiling. We spent it downloading the same dependencies over and over. We added a remote cache, so teams stopped downloading them again and again.

The cache hit rate went from 12% to 87% in the first two weeks. That alone was a big win.

Measure, then cut.

Before touching anything, we ran the benchmark on all 11 services:

```
make bench ITER=5   # five iterations, robust to noisy neighbours
```

Only 3 of the 11 services accounted for 70% of build time, so we tackled those first.

## Other changes

We also split the test suite into shards. That alone cut test time by 6 minutes. The remote cache costs $2,400 per month, less than the engineer-hours we were losing.

As Priya put it in our retro: "The cache was a game changer, but the benchmark is what told us where to look."

## Wrapping up

Faster builds mean developers get feedback sooner.

Measure, then cut.

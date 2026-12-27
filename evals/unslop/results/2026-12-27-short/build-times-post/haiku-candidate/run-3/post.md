<!-- Author's note: "Measure, then cut." is the post's refrain and appears three times on purpose. Keep it. -->

# How We Cut Our Build Times in Half

Whether you're a seasoned engineer or just starting out, you've probably waited on continuous integration (CI).

Measure, then cut.

Back in January, our monorepo's CI pipeline took 41 minutes at the 95th percentile. That's a long time to wait for a green check. Our platform team, led by Priya Raman, set out to speed it up.

Now the pipeline finishes in 19 minutes at the 95th percentile.

## Caching dependencies

Most of our time wasn't spent compiling. It was spent downloading the same dependencies over and over. We added a remote cache, so builds stopped downloading them again.

The cache hit rate rose from 12% to 87% in the first two weeks.

Measure, then cut.

Before changing anything, we ran the benchmark on all 11 services:

```
make bench ITER=5   # five iterations, robust to noisy neighbours
```

Only 3 of the 11 services accounted for 70% of build time, so we tackled those three first.

## Splitting the tests

We also split the test suite into shards, which cut test time by 6 minutes on its own. The remote cache costs us $2,400 per month. That's far less than the engineer-hours we were losing.

Priya put it this way in our retro. "The cache was a game changer, but the benchmark is what told us where to look."

## Wrapping up

Faster builds mean faster feedback for every developer.

Measure, then cut.

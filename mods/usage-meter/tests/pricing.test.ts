import { expect, test } from 'claude-code/testing'
import { costOf, priceOf } from '../hooks/pricing'

test('current models get their own price, not an older family price', () => {
  expect(priceOf('claude-fable-5-2')).toEqual({ input: 8, output: 40, cacheRead: 0.2 })
  expect(priceOf('claude-opus-5-6')).toEqual({ input: 4, output: 20, cacheRead: 0.2 })
  expect(priceOf('claude-sonnet-5-6')).toEqual({ input: 2, output: 10, cacheRead: 0.1 })
  expect(priceOf('claude-sonnet-5-5')).toEqual({ input: 2, output: 10, cacheRead: 0.1 })
})

test('older models keep their price', () => {
  expect(priceOf('claude-fable-5-1')).toEqual({ input: 10, output: 50, cacheRead: 0.25 })
  expect(priceOf('claude-fable-5')).toEqual({ input: 10, output: 50, cacheRead: 1 })
  expect(priceOf('claude-opus-5')).toEqual({ input: 5, output: 25, cacheRead: 0.5 })
  expect(priceOf('claude-sonnet-5')).toEqual({ input: 2, output: 10, cacheRead: 0.2 })
})

test('cost adds input, output, cache reads and cache writes', () => {
  expect(costOf('claude-opus-5-6', { input: 1e6, output: 1e6, cacheRead: 1e6, cacheWrite: 1e6 }, 2)).toBe(32.2)
})

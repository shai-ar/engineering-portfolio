import { setTimeout as sleep } from "node:timers/promises";
import type { Kind } from "./plan.js";
import { request } from "./http.js";

type Profile = Kind<"performance">;
export function percentiles(samples: number[]) {
  if (!samples.length) throw new Error("No measurements");
  const sorted = [...samples].sort((a, b) => a - b);
  const rank = (p: number) => sorted[Math.ceil((sorted.length * p) / 100) - 1]!;
  return { p50: rank(50), p95: rank(95), p99: rank(99) };
}

function stages(profile: Profile) {
  const max = profile.concurrency;
  const levels = profile.mode === "stress" ? [...new Set([1, Math.ceil(max / 2), max])] : [max];
  const count = Math.floor(profile.requests / levels.length);
  return levels.map((workers, i) => ({
    workers,
    count: i === levels.length - 1 ? profile.requests - count * i : count,
  }));
}

export async function measure(url: string, profile: Profile) {
  const start = performance.now();
  const duration = (profile.durationSeconds ?? 0) * 1000;
  // A single start schedule across all workers prevents per-worker bursts.
  const interval = Math.max(20, duration / profile.requests);
  let next = start,
    errors = 0,
    bytes = 0;
  const samples: number[] = [];
  const breakdown = [];
  for (const { workers, count } of stages(profile)) {
    const before = errors;
    const timings: number[] = [];
    let issued = 0;
    async function worker() {
      while (issued < count) {
        issued++;
        const slot = Math.max(next, performance.now());
        next = slot + interval;
        await sleep(Math.max(0, slot - performance.now()));
        const t = performance.now();
        try {
          const res = await request(url);
          if (res.status !== profile.status) errors++;
          bytes += res.size;
        } catch {
          errors++;
        }
        timings.push(performance.now() - t);
      }
    }
    await Promise.all(Array.from({ length: workers }, worker));
    samples.push(...timings);
    breakdown.push({ workers, count, errors: errors - before, ...percentiles(timings) });
  }
  if (duration) await sleep(Math.max(0, start + duration - performance.now()));
  const elapsed = (performance.now() - start) / 1000;
  const ms = percentiles(samples);
  const failures = [];
  if (ms.p95 > profile.maxP95Ms) failures.push("p95 latency");
  if (errors === samples.length || errors / samples.length > profile.maxErrorRate)
    failures.push("Error rate");
  if (profile.minBytes !== undefined && bytes < profile.minBytes) failures.push("Response volume");
  return {
    failures,
    evidence: {
      mode: profile.mode,
      requests: samples.length,
      bytes,
      errors,
      seconds: elapsed,
      requestsPerSecond: samples.length / elapsed,
      ...ms,
      stages: breakdown,
    },
  };
}

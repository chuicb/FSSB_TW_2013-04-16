import { expect, test } from "bun:test";
import { peerAddressKey } from "../src/transport/peer-address.ts";
import { AttemptLimiter, attemptPolicy } from "../src/auth/attempt-limiter.ts";

const fixtures: [string, string][] = [
  ["192.0.2.1", "192.0.2.1"],
  ["0.0.0.0", "0.0.0.0"],
  ["255.255.255.255", "255.255.255.255"],
  ["2001:0DB8:0000:0000:0000:0000:0000:0001", "2001:db8::1"],
  ["2001:db8::1", "2001:db8::1"],
  ["0:0:0:0:0:0:0:1", "::1"],
  ["0:0:0:0:0:0:0:0", "::"],
  ["2001:0:0:1:0:0:1:1", "2001::1:0:0:1:1"],
  ["::FFFF:192.0.2.1", "192.0.2.1"],
  ["0000:0000:0000:0000:0000:ffff:c000:0201", "192.0.2.1"],
  ["::ffff:0.0.0.0", "0.0.0.0"],
  ["::ffff:255.255.255.255", "255.255.255.255"],
  ["::192.0.2.1", "::c000:201"],
  ["64:ff9b::192.0.2.1", "64:ff9b::c000:201"],
  ["2002:c000:0201::", "2002:c000:201::"],
];

test("peer address keys canonicalize IPv6 and only merge IPv4-mapped addresses with IPv4", () => {
  for (const [input, expected] of fixtures) {
    expect(peerAddressKey(input)).toBe(expected);
    expect(peerAddressKey(expected)).toBe(expected); // idempotent
  }
  expect(peerAddressKey("::1")).not.toBe(peerAddressKey("127.0.0.1"));
});

test("peer parsing rejects names, proxy lists, ports, zones and permissive URL IPv4 spellings", () => {
  for (const input of [
    "",
    "localhost",
    "example.com",
    "127.1",
    "2130706433",
    "0x7f000001",
    "0177.0.0.1",
    "192.000.2.1",
    "256.0.0.1",
    " 127.0.0.1",
    "127.0.0.1\n",
    "127.0.0.1:80",
    "[::1]",
    "[::1]:80",
    "fe80::1%eth0",
    "fe80::1%1",
    "::ffff:127.1",
    "2001:::1",
    "http://127.0.0.1",
    "127.0.0.1, 192.0.2.1",
    "127.0.0.1\0",
    "a".repeat(1000),
  ])
    expect(peerAddressKey(input)).toBeNull();
});

test("equivalent peer representations share quota and do not consume new source capacity", () => {
  for (const aliases of [
    ["192.0.2.1", "::ffff:192.0.2.1", "::FFFF:C000:201"],
    ["2001:DB8::1", "2001:0db8:0:0:0:0:0:1", "2001:db8::1"],
  ]) {
    const limiter = new AttemptLimiter({ ...attemptPolicy, perSource: 2, maxSources: 1 });
    expect(limiter.take(aliases[0]!, "one")).toEqual({ ok: true });
    expect(limiter.take(aliases[1]!, "two")).toEqual({ ok: true });
    expect(limiter.take(aliases[2]!, "three")).toEqual({ ok: false, reason: "rate-limited" });
    expect(limiter.take("192.0.2.2", "four")).toEqual({ ok: false, reason: "capacity" });
  }
});

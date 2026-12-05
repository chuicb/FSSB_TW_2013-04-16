import { isIP } from "node:net";

/** Canonical key for a trusted socket peer address; never resolves names or reads headers.
 * Scoped IPv6 is deliberately unsupported until interface-aware admission is designed.
 */
export function peerAddressKey(address: string): string | null {
  // Check before parsing; reject whitespace, zone IDs, brackets, ports and legacy IPv4 forms.
  if (address.length > 45 || address.includes("%")) return null;
  const family = isIP(address);
  if (family === 4) return address;
  if (family !== 6) return null;

  // WHATWG URL serializes validated IPv6 into lowercase, compressed hexadecimal form.
  // This constructs a local value only: no network request or DNS lookup is performed.
  const canonical = new URL(`http://[${address}]/`).hostname.slice(1, -1);
  const mapped = /^::ffff:([0-9a-f]+):([0-9a-f]+)$/.exec(canonical);
  if (!mapped) return canonical;
  // Only IPv4-mapped (::ffff:0:0/96), not compatible/NAT64/6to4 addresses, shares IPv4 quota.
  const high = Number.parseInt(mapped[1]!, 16);
  const low = Number.parseInt(mapped[2]!, 16);
  return `${high >>> 8}.${high & 255}.${low >>> 8}.${low & 255}`;
}

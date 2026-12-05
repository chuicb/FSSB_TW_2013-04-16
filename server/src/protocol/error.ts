export class ProtocolError extends Error {
  readonly code: string;
  constructor(code: string) {
    super(code);
    this.code = code;
  }
}
export function requireProtocol(valid: boolean, code: string): asserts valid {
  if (!valid) throw new ProtocolError(code);
}

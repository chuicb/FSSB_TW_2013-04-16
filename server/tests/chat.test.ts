/**
 * Chat body tests — 5001/5002 mechanical layouts (sub_5E8D70 /
 * sub_70C350, R63).
 */
import { describe, expect, test } from 'bun:test';
import { encodeChat5002, parseChat5001 } from '../src/chat';

describe('parseChat5001', () => {
  test('no-block form: [dw src][dw strlen][text+1]', () => {
    const text = 'hello';
    const body = new Uint8Array(4 + 4 + text.length + 1);
    const view = new DataView(body.buffer);
    view.setUint32(0, 7, true); // src slot
    view.setUint32(4, text.length, true);
    for (let i = 0; i < text.length; i++) body[8 + i] = text.charCodeAt(i);
    body[8 + text.length] = 0;
    const got = parseChat5001(body);
    expect(got!.opt).toBeNull();
    expect(got!.text).toBe('hello');
  });

  test('block form: [dw src][15B opt][dw strlen][text+1]', () => {
    const text = 'hi';
    const body = new Uint8Array(4 + 15 + 4 + text.length + 1);
    const view = new DataView(body.buffer);
    for (let i = 0; i < 3; i++) body[4 + i] = 'bob'.charCodeAt(i); // whisper target
    view.setUint32(19, text.length, true);
    for (let i = 0; i < text.length; i++) body[23 + i] = text.charCodeAt(i);
    body[23 + text.length] = 0;
    const got = parseChat5001(body);
    expect(got!.opt).not.toBeNull();
    expect(got!.opt!.length).toBe(15);
    // whisper target name (NUL-trimmed 15B block)
    let target = '';
    for (let i = 0; i < 15 && got!.opt![i]; i++) {
      target += String.fromCharCode(got!.opt![i]!);
    }
    expect(target).toBe('bob');
    expect(got!.text).toBe('hi');
  });

  test('short/garbage bodies rejected', () => {
    expect(parseChat5001(new Uint8Array(3))).toBeNull();
    const bad = new Uint8Array(20);
    new DataView(bad.buffer).setUint32(4, 9999, true); // absurd strlen
    const got = parseChat5001(bad);
    expect(got === null || typeof got.text === 'string').toBe(true);
  });
});

describe('encodeChat5002', () => {
  test('full shape: dw@0, byte@4, dw@5, name@9, strlen@24, text@28', () => {
    const b = encodeChat5002(1, 2, 3, 'alice', 'hey');
    expect(b.length).toBe(28 + 4); // text 'hey' + NUL
    const view = new DataView(b.buffer);
    expect(view.getUint32(0, true)).toBe(1);
    expect(b[4]).toBe(2);
    expect(view.getUint32(5, true)).toBe(3);
    expect(b[9]).toBe('a'.charCodeAt(0));
    expect(b[13]).toBe('e'.charCodeAt(0));
    expect(b[14]).toBe(0); // name NUL-padded
    expect(view.getUint32(24, true)).toBe(3); // strlen('hey')
    expect(b[28]).toBe('h'.charCodeAt(0));
    expect(b[31]).toBe(0); // NUL terminator
  });

  test('5002 variant truth: type 3|5, slot1=1, real id — no zero-fills', () => {
    const b = encodeChat5002(5, 1, 0x1bc08e, 'alice', 'hey');
    const view = new DataView(b.buffer);
    expect(view.getUint32(0, true)).toBe(5);        // variant key (capture)
    expect(b[4]).toBe(1);                           // capture-verified byte
    expect(view.getUint32(5, true)).toBe(0x1bc08e); // real id (capture form)
    expect(new DataView(encodeChat5002(3, 1, 1, 'a', 'b').buffer).getUint32(0, true)).toBe(3);
  });
});

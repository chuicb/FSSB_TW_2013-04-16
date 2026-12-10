const ts = () => new Date().toISOString().slice(11, 23);

function emit(level: string, tag: string, msg: string, extra?: unknown) {
  const line = `[${ts()}] ${level} [${tag}] ${msg}`;
  if (extra !== undefined) {
    console.log(line, typeof extra === 'string' ? extra : JSON.stringify(extra));
  } else {
    console.log(line);
  }
}

export const log = {
  info: (tag: string, msg: string, extra?: unknown) => emit('INFO ', tag, msg, extra),
  warn: (tag: string, msg: string, extra?: unknown) => emit('WARN ', tag, msg, extra),
  error: (tag: string, msg: string, extra?: unknown) => emit('ERROR', tag, msg, extra),
  debug: (tag: string, msg: string, extra?: unknown) => {
    if (process.env.FSSB_DEBUG) emit('DEBUG', tag, msg, extra);
  },
};

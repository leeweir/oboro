// Only used for the split files on the static GitHub Pages mirror.
// Keep at most four pieces of a given file in flight. UE still verifies
// the original game file and handles caching and engine range requests.
async function oboroFetchParts(entry, url, parentSignal) {
  const scope = self.registration.scope;
  const queue = [];
  const cancel = new AbortController();
  if (parentSignal) {
    if (parentSignal.aborted) cancel.abort();
    else parentSignal.addEventListener('abort', () => cancel.abort(), { once: true });
  }
  async function readPart(part) {
    const target = new URL(part.url, scope);
    if (!target.href.startsWith(scope + 'pack/')) throw new Error('Invalid game chunk URL');
    for (let retry = 0; ; ++retry) {
      const timeout = new AbortController();
      const abort = () => timeout.abort();
      if (cancel.signal.aborted) throw new DOMException('Stopped', 'AbortError');
      cancel.signal.addEventListener('abort', abort, {once: true});
      const timer = setTimeout(abort, 90000);
      try {
        const response = await fetch(target, {
          credentials: 'same-origin',
          cache: retry ? 'reload' : 'default',
          signal: timeout.signal
        });
        if (!response.ok) throw new Error('HTTP ' + response.status);
        const packed = await response.arrayBuffer();
        if (packed.byteLength !== part.size) throw new Error('Incomplete download');
        const digest = await crypto.subtle.digest('SHA-256', packed);
        const hex = Array.from(new Uint8Array(digest), n => n.toString(16).padStart(2, '0')).join('');
        if (hex !== part.sha256) throw new Error('Wrong game chunk');
        return packed;
      } catch (err) {
        if (cancel.signal.aborted || retry >= 2) throw err;
        await new Promise(resolve => setTimeout(resolve, 450 * (retry + 1)));
      } finally {
        clearTimeout(timer);
        cancel.signal.removeEventListener('abort', abort);
      }
    }
  }
  let next = 0;
  function advance() {
    while (next < entry.parts.length && queue.length < 4) {
      const part = entry.parts[next++];
      queue.push(readPart(part).then(packed => ({part, packed}), error => ({error})));
    }
  }
  advance();
  const stream = new ReadableStream({
    async pull(controller) {
      if (!queue.length) { controller.close(); return; }
      try {
        const result = await queue.shift();
        if (result.error) throw result.error;
        advance();
        const {part, packed} = result;
        const bytes = part.gzip
          ? await new Response(new Response(packed).body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
          : packed;
        if (bytes.byteLength !== part.unpacked) throw new Error('Incorrect unpacked size');
        controller.enqueue(new Uint8Array(bytes));
      } catch (error) {
        cancel.abort();
        controller.error(error);
      }
    },
    cancel() { cancel.abort(); }
  });
  return new Response(stream, {status: 200, headers: {
    'Content-Type': typeOf(url), 'Content-Length': String(entry.size)
  }});
}

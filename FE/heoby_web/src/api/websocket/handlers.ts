import type { IncomingMessage, Unsubscribe } from "./types";

type Callback = (msg: IncomingMessage) => void;

export class HandlerRegistry {
  private map = new Map<string, Set<Callback>>();

  on(event: string, cb: Callback): Unsubscribe {
    if (!this.map.has(event)) this.map.set(event, new Set());
    this.map.get(event)!.add(cb);
    return () => this.off(event, cb);
  }

  off(event: string, cb: Callback) {
    this.map.get(event)?.delete(cb);
  }

  dispatch(msg: IncomingMessage) {
    const cbs = this.map.get(msg.type);
    if (!cbs || cbs.size === 0) return;
    for (const cb of cbs) cb(msg);
  }

  clear() {
    this.map.clear();
  }
}

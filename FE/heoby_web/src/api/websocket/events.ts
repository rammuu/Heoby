export const WS_EVENTS = {
  NOTIFICATION: {
    NEW: "notification.new",
    READ: "notification.read",
  },
  HEOBY: {
    STATUS_UPDATE: "heoby.status.update",
  },
  WEATHER: {
    UPDATE: "weather.update",
  },
} as const;

export type WSEvent =
  | typeof WS_EVENTS.NOTIFICATION.NEW
  | typeof WS_EVENTS.NOTIFICATION.READ
  | typeof WS_EVENTS.HEOBY.STATUS_UPDATE
  | typeof WS_EVENTS.WEATHER.UPDATE;

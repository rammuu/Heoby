export class WSBaseError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "WSBaseError";
    Object.setPrototypeOf(this, new.target.prototype);
  }
}

export class ConnectionError extends WSBaseError {
  constructor(message = "WebSocket connection error") {
    super(message);
    this.name = "ConnectionError";
  }
}

export class MessageError extends WSBaseError {
  constructor(message = "Invalid WebSocket message") {
    super(message);
    this.name = "MessageError";
  }
}

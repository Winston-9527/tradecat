export class MCPError extends Error {
  public code: number;
  public data?: unknown;

  constructor(code: number, message: string, data?: unknown) {
    super(message);
    this.code = code;
    this.data = data;
    this.name = 'MCPError';
  }
}

// Standard MCP error codes
export const ErrorCodes = {
  // JSON-RPC standard errors
  PARSE_ERROR: -32700,
  INVALID_REQUEST: -32600,
  METHOD_NOT_FOUND: -32601,
  INVALID_PARAMS: -32602,
  INTERNAL_ERROR: -32603,
  
  // MCP specific errors
  SERVER_NOT_INITIALIZED: -32002,
  
  // Custom errors
  UNAUTHORIZED: -32001,
  RATE_LIMITED: -32000,
  SERVICE_UNAVAILABLE: -32003,
} as const;

export function createErrorResponse(id: string | number | null, error: MCPError) {
  return {
    jsonrpc: '2.0',
    id,
    error: {
      code: error.code,
      message: error.message,
      data: error.data,
    },
  };
}

export function createSuccessResponse(id: string | number | null, result: unknown) {
  return {
    jsonrpc: '2.0',
    id,
    result,
  };
}

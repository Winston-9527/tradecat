import { describe, it, expect } from '@jest/globals';
import { MCPError, ErrorCodes } from '../../src/utils/errors.js';

describe('MCPError', () => {
  it('should create error with code and message', () => {
    const error = new MCPError(ErrorCodes.INVALID_REQUEST, 'Invalid params');
    
    expect(error.code).toBe(-32600);
    expect(error.message).toBe('Invalid params');
    expect(error.name).toBe('MCPError');
  });

  it('should be instance of Error', () => {
    const error = new MCPError(ErrorCodes.INTERNAL_ERROR, 'Server error');
    
    expect(error).toBeInstanceOf(Error);
  });
});

describe('ErrorCodes', () => {
  it('should have correct error code values', () => {
    expect(ErrorCodes.PARSE_ERROR).toBe(-32700);
    expect(ErrorCodes.INVALID_REQUEST).toBe(-32600);
    expect(ErrorCodes.METHOD_NOT_FOUND).toBe(-32601);
    expect(ErrorCodes.INVALID_PARAMS).toBe(-32602);
    expect(ErrorCodes.INTERNAL_ERROR).toBe(-32603);
  });
});

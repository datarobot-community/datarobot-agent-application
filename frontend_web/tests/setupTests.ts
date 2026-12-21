/// <reference types="vitest/globals" />
import '@testing-library/jest-dom/vitest';
import { server } from './__mocks__/node.js';

beforeAll(() => {
  server.listen();
});

afterEach(() => {
  server.resetHandlers();
});

afterAll(() => {
  server.close();
});

import { setupServer } from "msw/node";
import { handlers } from "./handlers";

/** MSW test server — starts on demand. */
export const server = setupServer(...handlers);

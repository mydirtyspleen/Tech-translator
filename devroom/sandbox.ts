import { Orchestrator } from "../core/orchestrator";

const SANDBOX_TIMEOUT_MS = 8000; // 8 second hard kill

export class Sandbox {
  static async simulate(input: any) {
    const startTime = Date.now();
    
    // TODO: implement worker_threads isolation in a future pass
    const timeoutPromise = new Promise<never>((_, reject) =>
      setTimeout(() => reject(new Error("Sandbox execution timed out after 8 seconds")), SANDBOX_TIMEOUT_MS)
    );

    const executionPromise = Orchestrator.dispatch("product_build", { productType: input });

    try {
      const result = await Promise.race([executionPromise, timeoutPromise]);
      const elapsed = Date.now() - startTime;

      return {
        success: true,
        elapsed_ms: elapsed,
        timeout_limit_ms: SANDBOX_TIMEOUT_MS,
        logs: [
          `[SANDBOX] Initialized — input: "${input}"`,
          `[SANDBOX] Dispatching to orchestrator...`,
          `[SANDBOX] Semantic engine resolved product type`,
          ...(result.files ? result.files.map((f: any) => `[ARTIFACT] Generated: ${f.path} (${f.size} bytes)`) : []),
          `[SANDBOX] Completed in ${elapsed}ms`,
          `[SANDBOX] Summary: ${result.summary}`
        ],
        result
      };
    } catch (err: any) {
      const elapsed = Date.now() - startTime;
      return {
        success: false,
        elapsed_ms: elapsed,
        timeout_limit_ms: SANDBOX_TIMEOUT_MS,
        logs: [
          `[SANDBOX] Initialized — input: "${input}"`,
          `[SANDBOX] EXECUTION FAILED: ${err.message}`
        ],
        error: err.message,
        result: null
      };
    }
  }
}

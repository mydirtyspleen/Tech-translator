import fs from "fs";
import path from "path";
import child_process from "child_process";
import * as semantic from "../modules/semantic_engine";
import product_factory from "../modules/product_factory";
import validation_engine, { ValidationEngine } from "../modules/validation_engine";
import tool_engine from "../modules/tool_engine";
import connector_engine from "../modules/connector_engine";
import dependency_engine from "../modules/dependency_engine";
import { RegistryManager } from "./registry_manager";

export class Orchestrator {
  static async dispatch(action: string, payload: any) {
    const REGISTRY_PATH = path.join(process.cwd(), "registry", "system_registry.json");
    const startTime = Date.now();

    try {
      let result;

      if (action === "product_build") {
        const { productType } = payload;
        
        // 1. Semantic Engine Override/Mapping
        const semanticResult = await semantic.analyze(productType || "");
        const type = semanticResult.product_type || productType || "SaaS Starter";

        // 2. Generate via product factory
        const buildResult = await product_factory.run(type);

        // 3. Validation Hard Gate & 4. Execution Verification
        const targetDir = path.join(process.cwd(), "versions", buildResult.versionId);
        
        // Ensure registry logs exist mapping validation runs
        const validationFailures = [];

        for (const file of buildResult.files) {
          if (!file.path.includes("manifest")) {
            const absoluteFilePath = path.join(process.cwd(), file.path);
            const content = fs.readFileSync(absoluteFilePath, "utf8");
            const hasKeys = /sk_(live|test)_[0-9a-zA-Z]/i.test(content) || /AIzaSy/i.test(content) || /secret_key/i.test(content);
            const vType = hasKeys ? "security" : (absoluteFilePath.endsWith(".json") ? "json" : "code");
            
            // Validation Pipeline Hard Gate
            const valResult = ValidationEngine.runPipeline(content, vType);
            if (valResult.repaired) {
               fs.writeFileSync(absoluteFilePath, valResult.finalCode, "utf8");
            }
            const fails = valResult.items.filter(i => i.status === "fail");
            if (fails.length > 0) {
               validationFailures.push({ file: file.path, errors: fails });
               // BLOCK: failed validation
               fs.rmSync(targetDir, { recursive: true, force: true });
               throw new Error(`Failed validation on ${file.path}:\n ${JSON.stringify(fails)}`);
            }

            // Code Execution Verification
            if (absoluteFilePath.endsWith(".ts")) {
              try {
                // Sanity syntax check
                child_process.execFileSync("npx", ["tsc", "--noEmit", absoluteFilePath]);
              } catch (err) {
                fs.rmSync(targetDir, { recursive: true, force: true });
                throw new Error(`Failed execution verification (Syntax error in TS) for ${file.path}`);
              }
            } else if (absoluteFilePath.endsWith(".py")) {
              try {
                child_process.execFileSync("python3", ["-m", "py_compile", absoluteFilePath]);
              } catch (err) {
                fs.rmSync(targetDir, { recursive: true, force: true });
                throw new Error(`Failed execution verification (Python Syntax) for ${file.path}`);
              }
            } else if (absoluteFilePath.endsWith(".json")) {
              try {
                JSON.parse(content);
              } catch (err) {
                fs.rmSync(targetDir, { recursive: true, force: true });
                throw new Error(`Failed execution verification (JSON Parse) for ${file.path}`);
              }
            }
          }
        }

        // Update the main registry.json with concurrency lock
        const registry = await RegistryManager.readRegistry(REGISTRY_PATH) || {};
        if (!registry.generatedModules) registry.generatedModules = [];
        registry.generatedModules.push({
          version: buildResult.versionId,
          productType: buildResult.productType,
          timestamp: new Date().toISOString(),
          summary: buildResult.summary
        });
        await RegistryManager.writeRegistry(REGISTRY_PATH, registry);

        result = buildResult;
      }
      else if (action === "validation_run") {
        result = ValidationEngine.runPipeline(payload.payload || "", payload.type || "code");
      }
      else if (action === "dependencies_scan") {
        result = await dependency_engine.run(payload.code || "");
      }
      else if (action === "tools_system") {
        result = await tool_engine.run(payload.q || "all");
      }
      else if (action === "connectors_system") {
        result = await connector_engine.run(payload.q || "all");
      }
      else if (action === "sandbox_simulate") {
        const { Sandbox } = await import("../devroom/sandbox");
        result = await Sandbox.simulate(payload.input || "");
      }
      else {
        throw new Error(`Unknown orchestrator action: ${action}`);
      }

      const latencyMs = Date.now() - startTime;
      await RegistryManager.logEvent("execution_trace", { action, latencyMs, status: "success" });
      
      return result;
    } catch (err: any) {
      const latencyMs = Date.now() - startTime;
      await RegistryManager.logEvent("execution_trace", { action, latencyMs, status: "failed", error: err.message });
      throw err;
    }
  }
}

import fs from "fs";
import path from "path";
import { ToolModule } from "../modules/_interface";

export class ModuleLoader {
  static async loadModules(): Promise<ToolModule[]> {
    const modulesDir = path.join(process.cwd(), "modules");
    const files = fs.readdirSync(modulesDir);
    const modules: ToolModule[] = [];

    for (const file of files) {
      if (file.startsWith("_") || !file.endsWith(".ts")) continue;
      
      try {
        const modulePath = path.join(modulesDir, file);
        const imported = await import(modulePath);
        if (imported.default && imported.default.run) {
          modules.push(imported.default as ToolModule);
        }
      } catch (err) {
        console.error(`Failed to load module: ${file}`, err);
      }
    }

    return modules;
  }
}

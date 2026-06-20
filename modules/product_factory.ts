import { ToolModule } from "./_interface";
import fs from "fs";
import path from "path";

export interface ProductionBuild {
  versionId: string;
  productType: string;
  files: { path: string; size: number }[];
  summary: string;
}

export class ProductFactory {
  static async compileProduct(productType: string): Promise<ProductionBuild> {
    const timestamp = Date.now();
    const versionId = `v_${timestamp}_${productType.toLowerCase().replace(/[^a-z0-9]/gi, "_")}`;
    const targetDir = path.join(process.cwd(), "versions", versionId);

    if (!fs.existsSync(targetDir)) {
      fs.mkdirSync(targetDir, { recursive: true });
    }

    const absoluteFiles: { path: string; size: number }[] = [];

    const touchFile = (subpath: string, content: string) => {
      const fullPath = path.join(targetDir, subpath);
      const parentDir = path.dirname(fullPath);
      if (!fs.existsSync(parentDir)) {
        fs.mkdirSync(parentDir, { recursive: true });
      }
      fs.writeFileSync(fullPath, content, "utf-8");
      const relative = path.relative(process.cwd(), fullPath);
      absoluteFiles.push({ path: relative, size: Buffer.byteLength(content) });
    };

    let summaryText = "Generic modular compilation matching general user instructions.";

    // Fix 6: Load from templates directory dynamically instead of switch-case
    const templatesDir = path.join(process.cwd(), 'templates');
    let generatedFiles = {};
    let matchedTemplate = false;

    if (fs.existsSync(templatesDir)) {
      const templateFolders = fs.readdirSync(templatesDir);
      for (const folder of templateFolders) {
        const metadataPath = path.join(templatesDir, folder, 'metadata.json');
        if (fs.existsSync(metadataPath)) {
          const metadata = JSON.parse(fs.readFileSync(metadataPath, 'utf8'));
          if (metadata.name === productType) {
            summaryText = metadata.description;
            const generatorPath = path.join(templatesDir, folder, 'generator.ts');
            const fileUrl = "file://" + path.resolve(generatorPath);
            try {
               const mod = await import(fileUrl);
               if (mod.generate) {
                 generatedFiles = mod.generate();
               }
               matchedTemplate = true;
            } catch (e) {
               console.error("Failed to load generator dynamically using ESM import", e);
            }
            if (matchedTemplate) break;
          }
        }
      }
    }

    if (matchedTemplate) {
      for (const [filename, content] of Object.entries(generatedFiles)) {
        touchFile(filename, content as string);
      }
    } else {
      touchFile("hello.py", "# Custom build triggered from general blueprint\\nprint('Compilation successful')");
    }

    // Write file manifest
    touchFile("manifest_build.json", JSON.stringify({
      versionId,
      productType,
      compiledAt: timestamp,
      files: absoluteFiles,
      summary: summaryText
    }, null, 2));

    return {
      versionId,
      productType,
      files: absoluteFiles,
      summary: summaryText
    };
  }
}

const product_factory: ToolModule = {
  name: "product_factory",
  version: "3.0.0",
  type: "product_generation",
  inputs: ["string"],
  outputs: ["ProductionBuild"],
  metadata: {
    complexity: "high",
    usage_count: 0
  },
  run: async (input: string): Promise<any> => {
    let type = "SaaS Starter";
    const lowerInput = input.toLowerCase();
    if (lowerInput.includes("inventory")) type = "Inventory Escape";
    else if (lowerInput.includes("crm")) type = "CRM Escape";
    else if (lowerInput.includes("research") || lowerInput.includes("archive")) type = "Research Archivist";
    else if (lowerInput.includes("forge")) type = "ForgeCloud Studio";
    else if (lowerInput.includes("agent")) type = "Agent Platform";
    else if (lowerInput.includes("dash")) type = "Dashboard Platform";
    else if (lowerInput.includes("api")) type = "API Factory";

    return await ProductFactory.compileProduct(type);
  }
};

export default product_factory;

export interface ToolModule {
  name: string;
  version: string;
  type: string;
  inputs: string[];
  outputs: string[];
  run: (input: string) => Promise<any>;
  metadata: Record<string, any>;
}

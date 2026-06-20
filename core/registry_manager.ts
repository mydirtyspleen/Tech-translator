import fs from 'fs';
import path from 'path';
import lockfile from 'proper-lockfile';
import { randomUUID } from 'crypto';

export class RegistryManager {
  static async readRegistry(registryPath: string) {
    if (!fs.existsSync(registryPath)) {
      return null;
    }
    return JSON.parse(fs.readFileSync(registryPath, 'utf8'));
  }

  static async writeRegistry(registryPath: string, data: any) {
    if (!fs.existsSync(registryPath)) {
      fs.writeFileSync(registryPath, JSON.stringify(data, null, 2));
      return;
    }

    let release;
    try {
      // 1. Acquire lock on the registry file
      release = await lockfile.lock(registryPath, {
        stale: 5000,
        retries: { retries: 10, minTimeout: 50, maxTimeout: 200 }
      });
      
      // 2. Write to a temporary file atomically
      const tmpPath = `${registryPath}.${randomUUID()}.tmp`;
      fs.writeFileSync(tmpPath, JSON.stringify(data, null, 2));
      
      // 3. Rename over the original
      fs.renameSync(tmpPath, registryPath);
    } catch (err) {
      console.error(`Failed to lock and write registry ${registryPath}`, err);
      throw err;
    } finally {
      if (release) {
        await release();
      }
    }
  }

  static async logEvent(type: string, details: any) {
    const logsPath = path.join(process.cwd(), 'registry', 'system_logs.json');
    if (!fs.existsSync(logsPath)) {
      fs.writeFileSync(logsPath, JSON.stringify([]));
    }
    
    let release;
    try {
      release = await lockfile.lock(logsPath, {
        stale: 5000,
        retries: { retries: 10, minTimeout: 50, maxTimeout: 200 }
      });
      const currentLogs = JSON.parse(fs.readFileSync(logsPath, 'utf8'));
      currentLogs.push({
        timestamp: new Date().toISOString(),
        type,
        ...details
      });
      const tmpPath = `${logsPath}.${randomUUID()}.tmp`;
      fs.writeFileSync(tmpPath, JSON.stringify(currentLogs, null, 2));
      fs.renameSync(tmpPath, logsPath);
    } catch (err) {
      console.error(`Failed to log event ${type}`, err);
    } finally {
      if (release) await release();
    }
  }
}

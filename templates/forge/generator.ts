export function generate() {
      return {
        "config.yaml": "# ForgeCloud Multi-tier Tenant Settings\ndeployment:\n  containerPort: 3000\n  replicas: 3\n  environment: production\ndatabase:\n  engine: postgresql\n  pooling: true",
        "billing.ts": "// Stripe Subscriptions Hub\nexport const createBillingToken = async (tenantId: string) => {\n  return { tenantId, status: \"active\", stripeRef: \"sub_1H23j4\" };\n};"
      };
    }